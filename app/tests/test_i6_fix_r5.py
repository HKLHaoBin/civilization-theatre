import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from app.adjudication import Adjudicator
from app.scenario import validate_scenario
from app.world import WorldError, WorldStore

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
SCRATCH = Path('C:/Users/We3q/AppData/Local/hermes/cache/scratch')


class I6FixR5Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.geography_path = DATA / 'geography.json'
        cls.geography = json.loads(cls.geography_path.read_text(encoding='utf-8'))

    def test_resolve_non_optin_crisis_actions_reject_without_technical_pause(self):
        with tempfile.TemporaryDirectory(prefix='i6-r5-optin-', dir=SCRATCH) as directory:
            root = Path(directory)
            legacy = json.loads((DATA / 'scenarios' / 'iron-4.json').read_text(encoding='utf-8'))
            legacy['geography_sha256'] = hashlib.sha256(self.geography_path.read_bytes()).hexdigest()
            scenario = root / 'scenario.json'
            scenario.write_text(json.dumps(legacy, ensure_ascii=False), encoding='utf-8')

            for action in ('crisis_message', 'crisis_command', 'crisis_respond'):
                with self.subTest(action=action):
                    world = WorldStore(root / (action + '.sqlite'), scenario_path=scenario)
                    world.initialize()
                    world.control('resume')
                    adjudicator = Adjudicator(world)
                    before = world.snapshot()
                    self.assertIsNotNone(before)
                    assert before is not None
                    person = before['persons'][0]
                    target = next(item for item in before['persons'] if item['id'] != person['id'])
                    bodies = {
                        'crisis_message': {
                            'action': action, 'to': target['id'],
                            'text': 'redacted message', 'visibility': 'recipient',
                        },
                        'crisis_command': {
                            'action': action, 'to': target['id'],
                            'text': 'redacted command',
                        },
                        'crisis_respond': {
                            'action': action, 'message_id': 'missing-message',
                            'outcome': 'accepted', 'text': 'redacted response',
                        },
                    }

                    def provider(payload, body=bodies[action]):
                        state = payload['world']
                        return {
                            'world_id': state['world_id'],
                            'base_revision': state['revision'],
                            'ruling': '成功',
                            'reason': 'redacted reason',
                            'goal': 'redacted goal',
                            'costs': [],
                            'benefits': [],
                            'effects': [body],
                        }

                    intent_id = 'r5-' + action
                    with self.assertRaises(WorldError) as error:
                        adjudicator.resolve(
                            person['id'], intent_id, 'redacted proposal', provider)
                    self.assertEqual(error.exception.code, 'UNSUPPORTED')
                    after = world.snapshot()
                    self.assertIsNotNone(after)
                    assert after is not None
                    self.assertEqual(after['status'], 'running')
                    self.assertIsNone(world.receipt(person['id'], intent_id))


if __name__ == '__main__':
    unittest.main()
