import copy
import json
import tempfile
import unittest
from pathlib import Path

from app.scenario import ScenarioError, validate_scenario
from app.world import WorldStore, _crisis_on_death, _crisis_on_successor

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

    def test_fresh_four_five_six_country_crisis_scenarios_validate(self):
        for count in (4, 5, 6):
            config = self._config(count)
            self.assertEqual(config['country_count'], count)
            self.assertEqual(len(config['crisis_episode']['country_ids']), count)
            self.assertEqual(config['crisis_episode']['version'], 'p10-crisis-episode-v1')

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
        self.assertEqual(state['_messages'][successor['id']][0]['text'], 'public inheritance text')
        self.assertNotIn('public inheritance text', json.dumps(WorldStore._public(state), ensure_ascii=False))


if __name__ == '__main__':
    unittest.main()
