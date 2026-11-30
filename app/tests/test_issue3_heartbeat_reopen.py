"""I3 heartbeat and horizon-reopen contracts; local SQLite only."""
import json
import tempfile
import threading
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from app.actor_execution import (_StorageRetryStopped, ActorRunError, Attempt,
                                 ExecutionPolicy, storage_retry)
from app.coordinator_execution import CoordinatorAttempt, CoordinatorPermit
from app.scenario import source_digest
from app.world import DAY, WorldError, WorldStore

SCRATCH = Path('C:/Users/We3q/AppData/Local/hermes/cache/scratch')


class Issue3HeartbeatReopenTests(TestCase):
    def test_root_heartbeat_retries_the_original_permit_until_early_success(self):
        class RenewingWorld:
            def __init__(self):
                self.calls = []
                self.ready = threading.Event()

            def renew_coordinator_execution(self, permit, *, ttl_seconds):
                self.calls.append((permit, ttl_seconds))
                if len(self.calls) < 3:
                    raise WorldError('EXECUTION_STORAGE_BUSY', 'synthetic local contention')
                self.ready.set()
                return permit

        world = RenewingWorld()
        permit = CoordinatorPermit('world-1', 'original-token', 1)
        policy = ExecutionPolicy(ttl_seconds=1, renew_interval_seconds=.01,
                                busy_budget_seconds=.5)
        attempt = CoordinatorAttempt(world, permit, policy)
        failures = []
        attempt.start(lambda: failures.append(attempt.failure))
        try:
            self.assertTrue(world.ready.wait(2))
        finally:
            self.assertTrue(attempt.finish())
        self.assertEqual(failures, [])
        self.assertIsNone(attempt.failure)
        self.assertGreaterEqual(len(world.calls), 3)
        self.assertEqual({id(call[0]) for call in world.calls}, {id(permit)})
        self.assertEqual({call[1] for call in world.calls}, {1})

    def test_root_stop_during_backoff_joins_without_turning_stop_into_failure(self):
        entered = threading.Event()

        class BusyWorld:
            def renew_coordinator_execution(self, permit, *, ttl_seconds):
                entered.set()
                raise WorldError('EXECUTION_STORAGE_BUSY', 'synthetic local contention')

        attempt = CoordinatorAttempt(
            BusyWorld(), CoordinatorPermit('world-1', 'original-token', 1),
            ExecutionPolicy(ttl_seconds=1, renew_interval_seconds=.01, busy_budget_seconds=.5),
        )
        failures = []
        attempt.start(lambda: failures.append(attempt.failure))
        self.assertTrue(entered.wait(2))
        self.assertTrue(attempt.finish())
        self.assertEqual(failures, [])
        self.assertIsNone(attempt.failure)
        thread = attempt.thread
        self.assertIsNotNone(thread)
        assert thread is not None
        self.assertFalse(thread.is_alive())

    def test_heartbeat_post_backoff_guard_preserves_deadline_and_does_not_redispatch(self):
        permit = CoordinatorPermit('world-1', 'original-token', 1)
        attempt = Attempt(permit, ExecutionPolicy(ttl_seconds=1, renew_interval_seconds=.01,
                                                  busy_budget_seconds=.5, act_deadline_seconds=.5))
        calls = []

        class Gate(threading.Event):
            def wait(self, timeout=None):
                attempt.deadline = 0
                return super().wait(0)

        attempt.stop = Gate()

        def busy_request():
            calls.append(True)
            raise ActorRunError('EXECUTION_STORAGE_BUSY')

        with self.assertRaises(ActorRunError) as caught:
            storage_retry(
                busy_request,
                attempt.policy,
                deadline=attempt.deadline,
                stop=attempt.stop,
                _heartbeat_deadline=True,
                _heartbeat_check=attempt.check,
            )
        self.assertEqual(caught.exception.code, 'ACTOR_EXECUTION_DEADLINE')
        self.assertEqual(calls, [True])

    def test_actor_stop_on_final_busy_retry_is_clean_shutdown(self):
        from contextlib import nullcontext

        calls = []
        third_failure = threading.Event()
        attempt = Attempt(
            CoordinatorPermit('world-1', 'original-token', 1),
            ExecutionPolicy(ttl_seconds=1, renew_interval_seconds=.01,
                            busy_budget_seconds=.5, act_deadline_seconds=.5),
        )

        class BusyWorld:
            def _actor_attempt(self, current):
                return nullcontext()

            def renew_actor_execution(self, permit, *, ttl_seconds, coordinator=None):
                calls.append((permit, ttl_seconds, coordinator))
                if len(calls) == 3:
                    third_failure.set()
                    attempt.stop.set()
                raise ActorRunError('EXECUTION_STORAGE_BUSY')

        attempt.start(BusyWorld())
        try:
            self.assertTrue(third_failure.wait(2))
        finally:
            self.assertTrue(attempt.finish())
        self.assertEqual(len(calls), 3)
        self.assertIsNone(attempt.failure)

    def test_storage_retry_fences_stop_set_after_final_heartbeat_check(self):
        attempt = Attempt(
            CoordinatorPermit('world-1', 'original-token', 1),
            ExecutionPolicy(ttl_seconds=1, renew_interval_seconds=.01,
                            busy_budget_seconds=.5, act_deadline_seconds=.5),
        )
        calls = []
        checks = []

        def busy_request():
            calls.append(True)
            raise ActorRunError('EXECUTION_STORAGE_BUSY')

        def heartbeat_check():
            attempt.check()
            checks.append(True)
            if len(checks) == 3:
                with attempt._lifecycle:
                    attempt.stop.set()  # The Attempt.finish() race after the check.

        with self.assertRaises(_StorageRetryStopped):
            storage_retry(
                busy_request,
                attempt.policy,
                deadline=attempt.deadline,
                stop=attempt.stop,
                _heartbeat_deadline=True,
                _heartbeat_check=heartbeat_check,
            )
        self.assertEqual(calls, [True, True, True])
        self.assertIsNone(attempt.failure)

    def test_actor_maintenance_fences_finish_race_before_recording_busy_failure(self):
        from contextlib import nullcontext
        from app import actor_execution

        calls = []
        third_failure = threading.Event()
        attempt = Attempt(
            CoordinatorPermit('world-1', 'original-token', 1),
            ExecutionPolicy(ttl_seconds=1, renew_interval_seconds=.01,
                            busy_budget_seconds=.5, act_deadline_seconds=.5),
        )

        class BusyWorld:
            def _actor_attempt(self, current):
                return nullcontext()

            def renew_actor_execution(self, permit, *, ttl_seconds, coordinator=None):
                calls.append((permit, ttl_seconds, coordinator))
                if len(calls) == 3:
                    third_failure.set()
                raise ActorRunError('EXECUTION_STORAGE_BUSY')

        original = actor_execution.storage_retry
        checks = []

        def raced_retry(function, policy, **kwargs):
            checked = kwargs['_heartbeat_check']

            def finish_after_check():
                checked()
                checks.append(True)
                if len(checks) == 3:
                    with attempt._lifecycle:
                        attempt.stop.set()

            kwargs['_heartbeat_check'] = finish_after_check
            return original(function, policy, **kwargs)

        with patch.object(actor_execution, 'storage_retry', raced_retry):
            attempt.start(BusyWorld())
            try:
                self.assertTrue(third_failure.wait(2))
            finally:
                self.assertTrue(attempt.finish())
        self.assertEqual(len(calls), 3)
        self.assertIsNone(attempt.failure)

    def test_exact_90_day_pause_cold_reopen_and_continuation_keep_world_identity(self):
        with tempfile.TemporaryDirectory(prefix='i3-horizon-', dir=SCRATCH) as directory:
            root = Path(directory)
            source = json.loads((Path(__file__).parents[1] / 'data/scenarios/iron-4.json').read_text(encoding='utf-8'))
            legacy = {key: source[key] for key in (
                'geography_sha256', 'horizon_days', 'daily_consumption', 'harvest_day',
                'harvest_quantity', 'investigation_seconds', 'local_message_seconds',
                'country_count', 'version', 'assumptions', 'pathology')}
            legacy.update(
                population=1000,
                grain=100000,
                pairs=[['place-0', 'place-1'], ['place-10', 'place-78'],
                       ['place-3', 'place-65'], ['place-37', 'place-80']],
            )
            scenario = root / 'scenario.json'
            legacy['geography_sha256'] = source_digest(
                (Path(__file__).parents[1] / 'data/geography.json').read_bytes())
            scenario.write_text(json.dumps(legacy, ensure_ascii=False), encoding='utf-8')
            path = root / 'world.sqlite'
            world = WorldStore(path, scenario_path=scenario)
            initial = dict(world.initialize())
            world.control('resume')
            paused = dict(world.advance(90 * DAY))
            self.assertEqual((paused['time'], paused['horizon'], paused['status']),
                             (90 * DAY, 90 * DAY, 'horizon_paused'))

            reopened = WorldStore(path, scenario_path=scenario)
            self.assertEqual(dict(reopened.initialize()), paused)
            reopened.control('resume')
            continued = dict(reopened.advance(90 * DAY + 1))
            self.assertEqual(continued['world_id'], initial['world_id'])
            self.assertEqual(continued['time'], 90 * DAY + 1)
            self.assertEqual(continued['horizon'], 180 * DAY)
            self.assertEqual(continued['status'], 'running')
            self.assertEqual(
                [event['kind'] for event in continued['events'] if event['kind'] == 'horizon_extended'],
                ['horizon_extended'],
            )


if __name__ == '__main__':
    import unittest
    unittest.main()
