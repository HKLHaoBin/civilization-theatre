import copy
import hashlib
import json
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from app.adjudication import Adjudicator, _public_trace_effects
from app.coordinator_scheduler import DOMAIN_ACTIONS, effect_or_reject
from app.crisis import crisis_digest
from app.scenario import validate_scenario
from app.server import Coordinator
from app.world import DomainActionError, WorldError, WorldStore

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
SCRATCH = Path('C:/Users/We3q/AppData/Local/hermes/cache/scratch')


class I6FixR4Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.geography = json.loads((DATA / 'geography.json').read_text(encoding='utf-8'))

    def _config(self, name):
        return validate_scenario(
            json.loads((DATA / 'scenarios' / name).read_text(encoding='utf-8')),
            self.geography,
        )

    def _state(self, name='crisis-v1-iron-4.json'):
        config = self._config(name)
        return WorldStore(SCRATCH / ('i6-r4-' + name))._initial_state(config, self.geography)

    def test_public_adjudication_trace_redacts_crisis_text_and_keeps_digest(self):
        private_texts = {
            'crisis_message': 'PRIVATE_MESSAGE_TEXT_R4',
            'crisis_command': 'PRIVATE_COMMAND_TEXT_R4',
            'crisis_respond': 'PRIVATE_RESPONSE_TEXT_R4',
        }
        effects = [
            {'action': 'crisis_message', 'to': 'person-country-1-finance',
             'text': private_texts['crisis_message'], 'visibility': 'recipient'},
            {'action': 'crisis_command', 'to': 'person-country-1-finance',
             'text': private_texts['crisis_command']},
            {'action': 'crisis_respond', 'message_id': 'crisis-message-redacted',
             'outcome': 'accepted', 'text': private_texts['crisis_respond']},
        ]
        public_effects = _public_trace_effects(effects)
        trace = {'proposals': [{'decisions': [{'effects': public_effects}]}]}
        self.assertEqual(
            [effect['text'] for effect in effects], list(private_texts.values()))
        trace_json = json.dumps(trace, ensure_ascii=False)
        for text in private_texts.values():
            self.assertNotIn(text, trace_json)
        for effect, source in zip(public_effects, effects):
            self.assertNotIn('text', effect)
            self.assertEqual(effect['text_sha256'], crisis_digest(source['text']))

        coordinator = object.__new__(Coordinator)
        coordinator.world = SimpleNamespace(
            snapshot=lambda _seq=None: {'world_id': 'redacted-world', 'revision': 1})
        coordinator.actors = SimpleNamespace(
            adjudicator=SimpleNamespace(trace=lambda seq=None: trace))
        coordinator.busy = False
        coordinator.stop = threading.Event()
        coordinator.error = None
        state_json = json.dumps(coordinator.snapshot(), ensure_ascii=False)
        for text in private_texts.values():
            self.assertNotIn(text, state_json)

    def test_non_optin_crisis_actions_reject_before_staging_and_commit_pause(self):
        with tempfile.TemporaryDirectory(prefix='i6-r4-optin-', dir=SCRATCH) as directory:
            root = Path(directory)
            source = DATA / 'scenarios' / 'iron-4.json'
            scenario = root / 'scenario.json'
            legacy = json.loads(source.read_text(encoding='utf-8'))
            legacy['geography_sha256'] = hashlib.sha256(
                (DATA / 'geography.json').read_bytes()).hexdigest()
            scenario.write_text(json.dumps(legacy, ensure_ascii=False), encoding='utf-8')
            world = WorldStore(root / 'world.sqlite', scenario_path=scenario)
            world.initialize()
            initial_status = world.snapshot()['status']
            state = world._initial_state(validate_scenario(legacy, self.geography), self.geography)
            person = state['persons'][0]
            target = next(item for item in state['persons'] if item['id'] != person['id'])
            bodies = {
                'crisis_message': {'action': 'crisis_message', 'to': target['id'],
                                   'text': 'redacted message', 'visibility': 'recipient'},
                'crisis_command': {'action': 'crisis_command', 'to': target['id'],
                                   'text': 'redacted command'},
                'crisis_respond': {'action': 'crisis_respond', 'message_id': 'redacted-message',
                                   'outcome': 'accepted', 'text': 'redacted response'},
            }
            adjudicator = object.__new__(Adjudicator)
            adjudicator.world = world
            for action, body in bodies.items():
                with self.subTest(boundary='validation', action=action):
                    with self.assertRaises(WorldError) as error:
                        world._validate_body(body, state=state)
                    self.assertEqual(error.exception.code, 'UNSUPPORTED')
                with self.subTest(boundary='compile', action=action):
                    with self.assertRaises(WorldError) as error:
                        adjudicator._compile({'effects': [body]}, state=state)
                    self.assertEqual(error.exception.code, 'UNSUPPORTED')
                with self.subTest(boundary='application', action=action):
                    with self.assertRaises(WorldError) as error:
                        world._apply_action(copy.deepcopy(state), person, 'r4-' + action, body, '成功')
                    self.assertEqual(error.exception.code, 'UNSUPPORTED')
                with self.subTest(boundary='submit', action=action):
                    with self.assertRaises(WorldError) as error:
                        world.submit(person['id'], 'r4-submit-' + action, body)
                    self.assertEqual(error.exception.code, 'UNSUPPORTED')
                    self.assertEqual(world.snapshot()['status'], initial_status)
                    with closing(sqlite3.connect(world.db_path)) as db:
                        self.assertEqual(db.execute('SELECT count(*) FROM intents').fetchone(), (0,))

            class FakeDB:
                def execute(self, _sql, _args=()):
                    return SimpleNamespace(fetchone=lambda: [None])

            class FakeWorld:
                def __init__(self):
                    self.state = {'world_id': 'legacy-world', 'status': 'running', '_config': {}}
                    self.paused = False

                def _text(self, _value, _code='INVALID_BODY'):
                    return None

                def _mutate(self, operation, **_kwargs):
                    return operation(self.state, FakeDB())

                def _lifecycle_check(self, _db, _state):
                    return None

                def technical_pause(self, *_args, **_kwargs):
                    self.paused = True

            fake_world = FakeWorld()
            adjudicator = object.__new__(Adjudicator)
            adjudicator.world = fake_world
            adjudicator._bound_proposal = lambda *_args: None
            adjudicator._load = lambda *_args: {
                'effects': [bodies['crisis_message']],
            }
            adjudicator._compile = lambda *_args, **_kwargs: (
                (_ for _ in ()).throw(WorldError('UNSUPPORTED', 'redacted opt-in rejection')))
            with patch('app.coordinator_scheduler.rejected_result', return_value=None), self.assertRaises(WorldError) as error:
                adjudicator.commit('person-1', 'r4-legacy-adjudication', 1)
            self.assertEqual(error.exception.code, 'UNSUPPORTED')
            self.assertFalse(fake_world.paused)

    def test_optin_reroute_target_errors_are_stable_domain_rejections(self):
        world = WorldStore(SCRATCH / 'i6-r4-targets.sqlite')
        state = self._state()
        person = next(item for item in state['persons'] if item['office'] == 'king')
        target = next(item for item in state['persons'] if item['id'] != person['id'])
        for action in ('send', 'command'):
            with self.subTest(action=action, target='self'):
                with self.assertRaises(DomainActionError) as error:
                    world._apply_action(
                        copy.deepcopy(state), person, 'r4-self-' + action,
                        {'action': action, 'to': person['id'], 'text': 'redacted'}, '成功')
                self.assertEqual((error.exception.code, error.exception.action),
                                 ('INVALID_TARGET', action))
            with self.subTest(action=action, target='dead'):
                dead_state = copy.deepcopy(state)
                dead_state['_lifecycle']['deaths'].append({'person_id': target['id']})
                with self.assertRaises(DomainActionError) as error:
                    world._apply_action(
                        dead_state, person, 'r4-dead-' + action,
                        {'action': action, 'to': target['id'], 'text': 'redacted'}, '成功')
                self.assertEqual((error.exception.code, error.exception.action),
                                 ('TARGET_NOT_ALIVE', action))

        self.assertTrue({'send', 'command'} <= DOMAIN_ACTIONS['INVALID_TARGET'])
        self.assertTrue({'send', 'command'} <= DOMAIN_ACTIONS['TARGET_NOT_ALIVE'])

    def test_registered_domain_mapping_projects_target_errors_to_rejection(self):
        for action, code in (
                ('send', 'INVALID_TARGET'), ('command', 'INVALID_TARGET'),
                ('send', 'TARGET_NOT_ALIVE'), ('command', 'TARGET_NOT_ALIVE')):
            with self.subTest(action=action, code=code), closing(sqlite3.connect(':memory:')) as db:
                db.row_factory = sqlite3.Row
                db.executescript(
                    'CREATE TABLE intents (id TEXT, person TEXT, payload TEXT, receipt TEXT);'
                    "INSERT INTO intents VALUES ('r4-intent','person-1','{}',NULL);"
                    'CREATE TABLE coordinator_activations ('
                    'world_id TEXT, activation_id TEXT, phase TEXT, '
                    'private_closed INTEGER, terminal_reason TEXT);'
                    "INSERT INTO coordinator_activations VALUES ('world-1','activation-1','candidate',0,NULL);"
                )
                row = {
                    'phase': 'candidate', 'window_id': 'window-1',
                    'activation_id': 'activation-1', 'request_sha256': 'request',
                    'candidate_sha256': 'candidate',
                }

                def effect(_state, _code=code, _action=action):
                    raise DomainActionError(_code, 'redacted domain target failure', _action)

                with patch('app.coordinator_scheduler.activation_row', return_value=row):
                    result = effect_or_reject(
                        SimpleNamespace(), db, {'world_id': 'world-1'}, 'person-1',
                        'r4-intent', None, effect)
                self.assertEqual(result['status'], 'domain_rejected')
                self.assertEqual((result['code'], result['action']), (code, action))
                self.assertEqual(tuple(db.execute(
                    'SELECT phase,terminal_reason FROM coordinator_activations').fetchone()),
                    ('rejected', code),
                )


if __name__ == '__main__':
    unittest.main()
