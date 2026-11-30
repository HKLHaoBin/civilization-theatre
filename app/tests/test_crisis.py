import copy
import json
import tempfile
import unittest
from pathlib import Path

from app.actors import ActorHost
from app.adjudication import _safe_provider_failure_code
from app.scenario import ScenarioError, source_digest, validate_scenario
from app.world import (
    WorldError,
    WorldStore,
    _crisis_on_death,
    _crisis_on_successor,
    _crisis_response_deliverable,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
SCRATCH = Path(r'C:/Users/We3q/AppData/Local/hermes/cache/scratch')


class CrisisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tempfile.tempdir = str(SCRATCH)
        cls.geography = json.loads((DATA / 'geography.json').read_text(encoding='utf-8'))

    def _config(self, count=4):
        path = DATA / 'scenarios' / f'crisis-v1-iron-{count}.json'
        return validate_scenario(
            json.loads(path.read_text(encoding='utf-8')), self.geography)

    def _state(self, count=4):
        config = self._config(count)
        return WorldStore(SCRATCH / f'crisis-unit-{count}.sqlite')._initial_state(
            config, self.geography)

    def _legacy_state(self):
        config = validate_scenario(
            json.loads((DATA / 'scenarios' / 'iron-4.json').read_text(encoding='utf-8')),
            self.geography)
        return WorldStore(SCRATCH / 'crisis-legacy.sqlite')._initial_state(config, self.geography)

    def _delivered_command(self, state, world, intent_id='command-fixture'):
        king = next(p for p in state['persons'] if p['id'] == 'person-country-1-king')
        target = next(p for p in state['persons'] if p['id'] == 'person-country-1-finance')
        effect = world._crisis_send(
            state, king, intent_id,
            {'action': 'crisis_command', 'to': target['id'], 'text': '请独立决定'},
            '成功', True, 'crisis_command')
        node = next(q for q in state['queue']
                    if q['kind'] == 'crisis_deliver' and q['message_id'] == effect['message_id'])
        state['queue'].remove(node)
        state['time'] = node['at']
        world._process_event(state, node)
        return king, target, effect

    def test_fresh_four_five_six_country_crisis_scenarios_validate(self):
        for count in (4, 5, 6):
            config = self._config(count)
            self.assertEqual(config['country_count'], count)
            self.assertEqual(len(config['crisis_episode']['country_ids']), count)
            self.assertEqual(config['crisis_episode']['version'], 'p10-crisis-episode-v1')

    def test_fresh_four_five_six_country_crisis_worlds_initialize(self):
        raw = (DATA / 'geography.json').read_bytes()
        lf = raw.replace(b'\r\n', b'\n')
        self.assertEqual(source_digest(lf), source_digest(lf.replace(b'\n', b'\r\n')))
        with tempfile.TemporaryDirectory(dir=SCRATCH) as directory:
            root = Path(directory)
            for count in (4, 5, 6):
                self.assertEqual(self._config(count)['geography_sha256'], source_digest(raw))
                world = WorldStore(
                    root / f'crisis-{count}.sqlite',
                    DATA / 'scenarios' / f'crisis-v1-iron-{count}.json')
                initial = world.initialize()
                self.assertEqual(initial['scenario_id'], f'crisis-v1-iron-{count}')
                self.assertEqual(len(initial['countries']), count)

    def test_crisis_requires_the_explicit_p04_and_p09_optins(self):
        config = json.loads(
            (DATA / 'scenarios' / 'crisis-v1-iron-4.json').read_text(encoding='utf-8'))
        config.pop('lifecycle')
        with self.assertRaises(ScenarioError) as error:
            validate_scenario(config, self.geography)
        self.assertEqual(error.exception.code, 'INVALID_SCENARIO')

    def test_public_projection_does_not_contain_crisis_text(self):
        state = self._state()
        public = WorldStore._public(state)
        public_text = json.dumps(public, ensure_ascii=False)
        self.assertNotIn('第1条危机消息', public_text)
        decoded = public if isinstance(public, dict) else {}
        self.assertIn('crisis', decoded)
        self.assertEqual(decoded['crisis']['messages'][0]['status'], 'scheduled')
        self.assertNotIn('_crisis_payloads', decoded)

    def test_delayed_delivery_and_public_artifact_are_deterministic(self):
        first = self._state()
        second = copy.deepcopy(first)
        world = WorldStore(SCRATCH / 'crisis-determinism.sqlite')
        for state in (first, second):
            stimuli = sorted(
                (node for node in state['queue'] if node['kind'] == 'crisis_stimulus'),
                key=lambda node: (node['at'], node['seq']))
            for node in stimuli:
                state['queue'].remove(node)
                state['time'] = node['at']
                world._process_event(state, node)
            deliveries = sorted(
                (node for node in state['queue'] if node['kind'] == 'crisis_deliver'),
                key=lambda node: (node['at'], node['seq']))
            for node in deliveries:
                state['queue'].remove(node)
                state['time'] = node['at']
                world._process_event(state, node)
        self.assertEqual(first['_crisis'], second['_crisis'])
        self.assertEqual(first['_messages'], second['_messages'])
        self.assertEqual(
            [item['status'] for item in first['_crisis']['messages']],
            ['delivered', 'delivered', 'delivered'])
        self.assertEqual(len(first['_crisis']['artifacts']), 2)
        self.assertNotIn('第1条危机消息', json.dumps(WorldStore._public(first), ensure_ascii=False))

    def test_authority_checked_command_and_independent_response(self):
        state = self._state()
        world = WorldStore(SCRATCH / 'crisis-command.sqlite')
        king = next(p for p in state['persons'] if p['id'] == 'person-country-1-king')
        target = next(p for p in state['persons'] if p['id'] == 'person-country-1-finance')
        effect = world._apply_action(
            state, king, 'command-test',
            {'action': 'crisis_command', 'to': target['id'], 'text': '请独立决定'}, '成功')
        self.assertEqual(effect['command_id'], 'crisis-command-command-test')
        node = next(q for q in state['queue'] if q['kind'] == 'crisis_deliver')
        state['queue'].remove(node)
        state['time'] = node['at']
        world._process_event(state, node)
        recipient = next(p for p in state['persons'] if p['id'] == target['id'])
        response = world._apply_action(
            state, recipient, 'response-test',
            {'action': 'respond', 'command_id': effect['command_id'], 'accept': False}, '成功')
        self.assertEqual(response['outcome'], 'refused')
        self.assertEqual(state['_crisis']['commands'][0]['status'], 'refused')
        self.assertNotIn('请独立决定', json.dumps(WorldStore._public(state), ensure_ascii=False))

    def test_death_cleanup_extinction_and_public_inheritance_delivery(self):
        state = self._state()
        world = WorldStore(SCRATCH / 'crisis-inheritance.sqlite')
        king = next(p for p in state['persons'] if p['id'] == 'person-country-1-king')
        state['queue'] = [q for q in state['queue'] if q['kind'] != 'crisis_stimulus']
        recipient = next(p for p in state['persons'] if p['id'] == 'person-country-2-king')
        for item in state['_crisis']['messages']:
            item['status'] = 'sent'
            item['destination'] = recipient['location']
            item['due_at'] = 100 + len(item['id'])
        state['_crisis']['messages'][0]['sender_person_id'] = king['id']
        state['_crisis_payloads'][state['_crisis']['messages'][0]['id']] = 'public inheritance text'
        state['_crisis']['messages'][0]['visibility'] = 'public'
        state['_crisis']['messages'][0]['due_at'] = 100
        node = world._schedule(state, 100, 'crisis_deliver',
                              message_id=state['_crisis']['messages'][0]['id'])
        state['time'] = 100
        state['queue'].remove(node)
        world._process_event(state, node)
        for person in state['persons']:
            if person['country_id'] == 'country-1' and person.get('office_id') is not None:
                state['_lifecycle']['deaths'].append({'person_id': person['id']})
        death = {'id': 'death-test', 'person_id': king['id']}
        _crisis_on_death(state, death, state['revision'] + 1)
        self.assertEqual(state['_crisis']['country_status']['country-1'], 'extinct')
        successor = {
            'id': 'person-successor-test', 'name': '代理财政官', 'country_id': 'country-1',
            'office': 'finance', 'office_id': 'office-country-1-finance',
            'location': king['location'],
        }
        state['persons'].append(successor)
        state['_messages'][successor['id']] = []
        _crisis_on_successor(
            state,
            king['id'], successor['id'], successor['office_id'],
            'vacancy-test', state['revision'] + 1,
            {'kind': 'lifecycle_job', 'job_id': 'job-test', 'generation': 1,
             'request_id': 'request-test', 'committed_revision': state['revision'] + 1})
        self.assertEqual(state['_messages'][successor['id']], [])
        public = WorldStore._public(state)
        self.assertEqual(
            public['crisis']['inheritances'][0]['artifact_ids'],
            [public['crisis']['artifacts'][0]['id']])
        self.assertNotIn('public inheritance text', json.dumps(public, ensure_ascii=False))

    def test_death_cleanup_makes_delivered_command_terminal(self):
        state = self._state()
        world = WorldStore(SCRATCH / 'crisis-death-terminal.sqlite')
        issuer, recipient, effect = self._delivered_command(state, world, 'death-terminal')
        message = next(item for item in state['_crisis']['messages'] if item['id'] == effect['message_id'])
        command = next(item for item in state['_crisis']['commands'] if item['id'] == effect['command_id'])
        _crisis_on_death(state, {'id': 'death-terminal', 'person_id': issuer['id']}, state['revision'] + 1)
        self.assertEqual(message['status'], 'cancelled_by_death')
        self.assertEqual(command['status'], 'cancelled_by_death')
        legacy = next(item for item in state['_commands'] if item['id'] == effect['command_id'])
        self.assertFalse(legacy['delivered'])
        private_message = state['_messages'][recipient['id']][0]
        self.assertFalse(_crisis_response_deliverable(state, private_message, recipient['id']))
        with self.assertRaises(WorldError) as error:
            world._crisis_record_response(
                state, recipient, 'late-death-response', message, 'accepted', '', True)
        self.assertEqual(error.exception.code, 'CRISIS_MESSAGE_CANCELLED_BY_DEATH')
        self.assertEqual(command['status'], 'cancelled_by_death')

    def test_decision_timeout_records_unknown_and_rejects_late_response(self):
        state = self._state()
        world = WorldStore(SCRATCH / 'crisis-decision-timeout.sqlite')
        _, recipient, effect = self._delivered_command(state, world, 'decision-timeout')
        message = next(item for item in state['_crisis']['messages'] if item['id'] == effect['message_id'])
        timeout = next(q for q in state['queue']
                       if q['kind'] == 'crisis_decision_timeout' and q['message_id'] == message['id'])
        self.assertEqual(timeout['at'], message['decision_due_at'])
        private_message = state['_messages'][recipient['id']][0]
        self.assertTrue(_crisis_response_deliverable(state, private_message, recipient['id']))
        state['queue'].remove(timeout)
        state['time'] = timeout['at']
        world._process_event(state, timeout)
        response = next(item for item in state['_crisis']['responses'] if item['id'] == message['response_id'])
        command = next(item for item in state['_crisis']['commands'] if item['id'] == effect['command_id'])
        self.assertEqual(response['outcome'], 'unknown')
        self.assertEqual(message['terminal_reason'], 'decision_timeout')
        self.assertEqual(command['status'], 'unknown')
        self.assertFalse(_crisis_response_deliverable(state, private_message, recipient['id']))
        with self.assertRaises(WorldError) as error:
            world._apply_action(
                state, recipient, 'late-timeout-response',
                {'action': 'respond', 'command_id': effect['command_id'], 'accept': True}, '成功')
        self.assertEqual(error.exception.code, 'CRISIS_RESPONSE_LATE')
        self.assertEqual(command['status'], 'unknown')

    def test_crisis_response_without_optin_is_cleanly_unsupported(self):
        state = self._legacy_state()
        world = WorldStore(SCRATCH / 'crisis-legacy-response.sqlite')
        person = state['persons'][0]
        body = {'action': 'crisis_respond', 'message_id': 'missing',
                'outcome': 'accepted', 'text': 'redacted'}
        with self.assertRaises(WorldError) as validation_error:
            world._validate_body(body, state=state)
        self.assertEqual(validation_error.exception.code, 'UNSUPPORTED')
        with self.assertRaises(WorldError) as apply_error:
            world._apply_action(state, person, 'legacy-crisis-response', body, '成功')
        self.assertEqual(apply_error.exception.code, 'UNSUPPORTED')
        self.assertNotIn('_crisis', state)

    def test_successor_appointment_restores_extinct_country_status(self):
        state = self._state()
        successor_id = 'person-successor-status'
        state['_crisis']['country_status']['country-1'] = 'extinct'
        successor = {
            'id': successor_id, 'name': '代理财政官', 'country_id': 'country-1',
            'office': 'finance', 'office_id': 'office-country-1-finance',
            'location': 'place-1',
        }
        state['persons'].append(successor)
        source = {'kind': 'lifecycle_job', 'job_id': 'job-status', 'generation': 1,
                  'request_id': 'request-status', 'committed_revision': state['revision'] + 1}
        state['_lifecycle']['person_origins'][successor_id] = {
            'kind': 'dm_introduction', 'introduced_revision': 1,
            'identity': {k: successor[k] for k in ('id', 'name', 'country_id', 'office', 'office_id', 'location')},
            'source_ref': source,
        }
        state['_lifecycle']['tenures'].append({
            'id': 'tenure-office-country-1-finance:' + successor_id + ':' + str(state['revision'] + 1),
            'office_id': successor['office_id'], 'person_id': successor_id,
            'from_revision': state['revision'] + 1, 'to_revision': None, 'basis_refs': [], 'source_ref': source,
        })
        state['_messages'][successor_id] = []
        _crisis_on_successor(
            state, 'person-country-1-king', successor_id, successor['office_id'],
            'vacancy-status', state['revision'] + 1, source)
        self.assertEqual(state['_crisis']['country_status']['country-1'], 'active')
        self.assertEqual(
            [item['kind'] for item in state['_crisis']['transitions']
             if item.get('country_id') == 'country-1'][-1],
            'country_restored')
        self.assertEqual(state['crisis']['country_status']['country-1'], 'active')
        self.assertEqual(state['_messages'][successor_id], [])

    def test_scripted_fallback_skips_non_deliverable_crisis_messages(self):
        base = {
            'id': 'crisis-message-redacted', 'from': 'person-redacted-sender',
            'text': 'redacted crisis text', 'crisis_message_id': 'crisis-message-redacted',
            'command_id': 'crisis-command-redacted',
        }
        for role in ('king', 'finance'):
            for terminal in ('cancelled', 'timed_out', 'unknown', 'dead', 'terminal',
                             'already_responded', 'otherwise_non_deliverable'):
                with self.subTest(role=role, terminal=terminal):
                    message = dict(base, crisis_response_deliverable=False)
                    view = {
                        'person': {'office': role, 'card': {}}, 'messages': [message],
                        'contacts': [], 'observations': [],
                    }
                    action, _ = ActorHost._choose(view, [])
                    self.assertNotIn(action['action'], ('crisis_respond', 'respond'))
            message = dict(base, crisis_response_deliverable=True)
            view = {
                'person': {'office': role, 'card': {}}, 'messages': [message],
                'contacts': [], 'observations': [],
            }
            action, _ = ActorHost._choose(view, [])
            self.assertEqual(action['action'], 'crisis_respond')

    def test_provider_failure_code_is_bounded_and_redacted_publicly(self):
        class ProviderError(RuntimeError):
            code = 'token=PRIVATE prompt=NEVER_PUBLIC exception=raw-detail'

        error = ProviderError('token=PRIVATE prompt=NEVER_PUBLIC exception=raw-detail')
        self.assertEqual(_safe_provider_failure_code(error), 'PROVIDER_FAILURE')
        state = self._state()
        world = WorldStore(SCRATCH / 'crisis-provider-failure.sqlite')
        failure = world._crisis_failure(
            state, 'provider', error.code, person_id='person-country-1-king',
            intent_id='intent-redacted',
            cause_ref={'kind': 'provider', 'intent_id': 'intent-redacted',
                       'actor_person_id': 'person-country-1-king',
                       'world_revision': state['revision']})
        self.assertEqual(failure['code'], 'PROVIDER_FAILURE')
        public = json.dumps(WorldStore._public(state), ensure_ascii=False)
        self.assertNotIn(error.code, public)
        self.assertNotIn(str(error), public)


if __name__ == '__main__':
    unittest.main()
