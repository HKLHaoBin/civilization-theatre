import io
import json
import threading
import unittest
from contextlib import contextmanager, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from app.actor_execution import Attempt, ExecutionPolicy
from app.actors import ActorHost
from app.adjudication import _safe_provider_failure_code
from app.coordinator_execution import CoordinatorAttempt
from app.product_cli import ProductSession
from app.product_cli import main as product_main
from app.server import Coordinator
from app.world import WorldStore, _crisis_on_successor

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'


class _StorageBusy(Exception):
    code = 'EXECUTION_STORAGE_BUSY'


class _FakeWorker:
    def __init__(self):
        self.joined = []

    def join(self, timeout):
        self.joined.append(timeout)

    def is_alive(self):
        return False


class _FakeWorld:
    def __init__(self, renew):
        self._renew = renew

    @contextmanager
    def _actor_attempt(self, _attempt):
        yield

    def renew_actor_execution(self, *args, **kwargs):
        return self._renew(*args, **kwargs)

    def renew_coordinator_execution(self, *args, **kwargs):
        return self._renew(*args, **kwargs)


class _FakeSession:
    def __init__(self):
        self.world = SimpleNamespace(snapshot=lambda: {
            'world_id': 'world-redacted', 'revision': 1,
            'time': 0, 'status': 'user_paused',
        })
        self.calls = []

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def run(self, timeout):
        self.calls.append(('run', timeout))
        return self.world.snapshot()

    def resume(self, timeout):
        self.calls.append(('resume', timeout))
        return self.world.snapshot()

    def close(self):
        self.calls.append(('close',))


class I6FixR3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.geography = json.loads((DATA / 'geography.json').read_text(encoding='utf-8'))

    @classmethod
    def crisis_state(cls):
        from app.scenario import validate_scenario

        declaration = json.loads(
            (DATA / 'scenarios' / 'crisis-v1-iron-4.json').read_text(encoding='utf-8'))
        config = validate_scenario(declaration, cls.geography)
        return WorldStore(Path('redacted-crisis.sqlite'))._initial_state(config, cls.geography)

    def test_successor_keeps_private_map_empty_while_public_inheritance_restores_country(self):
        state = self.crisis_state()
        former = next(p for p in state['persons'] if p['id'] == 'person-country-1-king')
        successor_id = 'person-r3-successor'
        revision = state['revision'] + 1
        successor = {
            'id': successor_id, 'name': '公开代理财政官',
            'country_id': former['country_id'], 'office': 'finance',
            'office_id': 'office-country-1-finance', 'location': former['location'],
        }
        state['persons'].append(successor)
        state['_messages'][successor_id] = []
        state['_observations'][successor_id] = []
        source = {
            'kind': 'lifecycle_job', 'job_id': 'job-r3', 'generation': 1,
            'request_id': 'request-r3', 'committed_revision': revision,
        }
        state['_lifecycle']['person_origins'][successor_id] = {
            'kind': 'dm_introduction', 'introduced_revision': revision,
            'identity': {key: successor[key] for key in (
                'id', 'name', 'country_id', 'office', 'office_id', 'location')},
            'source_ref': source,
        }
        state['_lifecycle']['tenures'].append({
            'id': 'tenure-' + successor['office_id'] + ':' + successor_id + ':' + str(revision),
            'office_id': successor['office_id'], 'person_id': successor_id,
            'from_revision': revision, 'to_revision': None, 'basis_refs': [],
            'source_ref': source,
        })
        state['_crisis']['country_status']['country-1'] = 'extinct'
        state['_crisis']['artifacts'].append({
            'id': 'crisis-artifact-public-r3', 'intent_id': 'intent-public-r3',
            'message_id': 'crisis-message-public-r3',
            'author_person_id': former['id'], 'public': True,
            'created_at': 10, 'created_revision': 2,
            'content_sha256': 'redacted-artifact-digest',
            'cause_ref': {'kind': 'actor_intent', 'intent_id': 'intent-public-r3',
                          'actor_person_id': former['id'], 'at_revision': 2},
        })

        _crisis_on_successor(
            state, former['id'], successor_id, successor['office_id'],
            'vacancy-r3', revision, source)

        self.assertEqual(state['_messages'][successor_id], [])
        inheritance = state['_crisis']['inheritances'][-1]
        self.assertEqual(inheritance['artifact_ids'], ['crisis-artifact-public-r3'])
        self.assertEqual(state['_crisis']['country_status']['country-1'], 'active')
        self.assertEqual(state['crisis']['country_status']['country-1'], 'active')
        self.assertEqual(
            [item['kind'] for item in state['_crisis']['transitions'][-2:]],
            ['public_inheritance_delivered', 'country_restored'],
        )

    def test_scripted_fallback_skips_every_non_deliverable_crisis_branch(self):
        for role in ('king', 'finance', 'marshal'):
            for label in ('cancelled', 'timed-out', 'unknown', 'dead', 'terminal',
                          'already-responded', 'expired', 'otherwise-non-deliverable'):
                with self.subTest(role=role, status=label):
                    message = {
                        'id': 'private-' + label,
                        'from': 'redacted-sender', 'text': 'redacted crisis text',
                        'crisis_message_id': 'crisis-' + label,
                        'command_id': 'crisis-command-' + label,
                        'crisis_response_deliverable': False,
                    }
                    view = {
                        'person': {'office': role, 'card': {}},
                        'messages': [message], 'contacts': [],
                        'observations': [],
                    }
                    action, _ = ActorHost._choose(view, [])
                    self.assertNotEqual(action['action'], 'crisis_respond')
                    self.assertNotEqual(action['action'], 'respond')

    def test_provider_failure_public_code_is_bounded_and_redacted(self):
        class ProviderError(RuntimeError):
            code = 'raw-token=PRIVATE prompt=DO-NOT-PUBLISH detail=secret'

        error = ProviderError(ProviderError.code)
        self.assertEqual(_safe_provider_failure_code(error), 'PROVIDER_FAILURE')
        state = self.crisis_state()
        world = WorldStore(Path('redacted-provider.sqlite'))
        world._crisis_failure(
            state, 'provider', error.code,
            person_id='person-country-1-king', intent_id='intent-provider-r3',
            cause_ref={
                'kind': 'provider', 'intent_id': 'intent-provider-r3',
                'actor_person_id': 'person-country-1-king',
                'world_revision': state['revision'],
            },
        )
        public = json.dumps(WorldStore._public(state), ensure_ascii=False)
        self.assertIn('PROVIDER_FAILURE', public)
        self.assertNotIn(error.code, public)
        self.assertNotIn(str(error), public)

    def test_actor_heartbeat_stop_during_storage_backoff_is_clean(self):
        entered = threading.Event()
        attempt: Attempt

        def renew(*_args, **_kwargs):
            entered.set()
            attempt.stop.set()
            raise _StorageBusy()

        policy = ExecutionPolicy(
            ttl_seconds=3, renew_interval_seconds=0.01,
            busy_budget_seconds=0.5, act_deadline_seconds=1,
        )
        attempt = Attempt(SimpleNamespace(), policy)
        attempt.start(_FakeWorld(renew))
        self.assertTrue(entered.wait(1))
        attempt.thread.join(1)
        self.assertFalse(attempt.thread.is_alive())
        self.assertIsNone(attempt.failure)

    def test_coordinator_heartbeat_stop_during_storage_backoff_does_not_fail_children(self):
        entered = threading.Event()
        attempt: CoordinatorAttempt
        failures = []

        def renew(*_args, **_kwargs):
            entered.set()
            attempt.stop.set()
            raise _StorageBusy()

        policy = ExecutionPolicy(
            ttl_seconds=3, renew_interval_seconds=0.01,
            busy_budget_seconds=0.5, act_deadline_seconds=1,
        )
        attempt = CoordinatorAttempt(_FakeWorld(renew), SimpleNamespace(), policy)
        attempt.start(lambda: failures.append('failure'))
        self.assertTrue(entered.wait(1))
        attempt.thread.join(1)
        self.assertFalse(attempt.thread.is_alive())
        self.assertIsNone(attempt.failure)
        self.assertEqual(failures, [])

    def test_product_session_and_cli_preserve_run_resume_contract(self):
        snapshot = {
            'world_id': 'world-redacted', 'revision': 1,
            'time': 0, 'status': 'user_paused',
        }
        worker = _FakeWorker()
        calls = []
        coordinator = SimpleNamespace(
            worker=worker, error=None,
            run=lambda: calls.append(('run',)),
            resume=lambda: calls.append(('resume',)),
            start=lambda **kwargs: calls.append(('start', kwargs)),
        )
        session = object.__new__(ProductSession)
        object.__setattr__(session, 'coordinator', coordinator)
        object.__setattr__(session, 'world', SimpleNamespace(snapshot=lambda: snapshot))

        self.assertEqual(session.run(7), snapshot)
        self.assertEqual(session.resume(8), snapshot)
        self.assertEqual(calls, [('run',), ('resume',)])
        self.assertEqual(worker.joined, [7, 8])
        with self.assertRaisesRegex(ValueError, 'FINITE_RUN_TIMEOUT_REQUIRED'):
            session.run(0)
        with self.assertRaisesRegex(ValueError, 'FINITE_RESUME_TIMEOUT_REQUIRED'):
            session.resume(121)

        fake = _FakeSession()
        for command, method, timeout in (
                ('run', 'run', '3'), ('resume', 'resume', '4')):
            with self.subTest(command=command):
                fake.calls.clear()
                output = io.StringIO()
                with patch('app.product_cli.open_session', return_value=fake), redirect_stdout(output):
                    self.assertEqual(product_main([
                        '--data-dir', 'redacted', command,
                        '--provider', 'scripted-pi', '--timeout', timeout,
                    ]), 0)
                self.assertEqual(fake.calls[0], (method, float(timeout)))
                self.assertEqual(json.loads(output.getvalue())['product_runtime_executed'], True)

    def test_coordinator_run_and_resume_delegate_to_continuous_start(self):
        coordinator = object.__new__(Coordinator)
        calls = []
        coordinator.start = lambda continuous=False: calls.append({'continuous': continuous}) or {'accepted': True}
        self.assertEqual(Coordinator.run(coordinator), {'accepted': True})
        self.assertEqual(Coordinator.resume(coordinator), {'accepted': True})
        self.assertEqual(calls, [{'continuous': True}, {'continuous': True}])


if __name__ == '__main__':
    unittest.main()
