import json
import threading
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

from app.adjudication import Adjudicator, _public_trace_effects
from app.crisis import crisis_digest
from app.server import Coordinator


class _Rows:
    def __init__(self, rows):
        self.rows = list(rows)

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return list(self.rows)

    def __iter__(self):
        return iter(self.rows)


class _TraceDB:
    def __init__(self, state, decision):
        self.state = state
        self.decision = decision

    def execute(self, sql, _args=()):
        if sql == 'BEGIN':
            return _Rows([])
        if 'SELECT state FROM snapshots ORDER BY seq DESC LIMIT 1' in sql:
            return _Rows([(json.dumps(self.state, ensure_ascii=False),)])
        if "SELECT name FROM sqlite_master WHERE type='table'" in sql:
            return _Rows([(name,) for name in (
                'dm_timeline', 'dm_proposals', 'dm_decisions', 'intents')])
        if sql.startswith('SELECT p.intent_id,p.person_id,p.text'):
            return _Rows([('intent-r6', 'sender', 'public proposal', 1)])
        if sql.startswith('SELECT d.version,d.data,t.visible_from'):
            return _Rows([(1, json.dumps(self.decision, ensure_ascii=False), 1)])
        if sql.startswith('SELECT version,visible_from FROM dm_timeline'):
            return _Rows([])
        if sql.startswith('SELECT receipt FROM intents'):
            return _Rows([(None,)])
        raise AssertionError(f'unexpected trace query: {sql}')


class I6FixR6Tests(unittest.TestCase):
    def test_optin_rerouted_send_and_command_are_redacted_in_trace_and_snapshot(self):
        private_texts = {
            'send': 'PRIVATE_REROUTED_SEND_TEXT_R6',
            'command': 'PRIVATE_REROUTED_COMMAND_TEXT_R6',
        }
        effects = [
            {'action': 'send', 'to': 'target', 'text': private_texts['send']},
            {'action': 'command', 'to': 'target', 'text': private_texts['command']},
        ]
        decision = {
            'base_revision': 1,
            'ruling': '成功',
            'reason': 'public reason',
            'goal': 'public goal',
            'costs': [],
            'benefits': [],
            'effects': effects,
        }
        state = {
            'world_id': 'crisis-world-r6',
            'revision': 1,
            'persons': [{'id': 'sender', 'name': 'Sender'}],
            '_config': {'crisis_episode': {'version': 'p10-crisis-episode-v1'}},
        }
        db = _TraceDB(state, decision)
        adjudicator = object.__new__(Adjudicator)
        adjudicator.world = SimpleNamespace(db_path=Path(__file__))

        @contextmanager
        def read():
            yield db

        adjudicator._read = read
        trace = adjudicator.trace()
        public_effects = trace['proposals'][0]['decisions'][0]['effects']
        trace_json = json.dumps(trace, ensure_ascii=False)

        for effect, source in zip(public_effects, effects):
            self.assertNotIn('text', effect)
            self.assertEqual(effect['text_sha256'], crisis_digest(source['text']))
        for text in private_texts.values():
            self.assertNotIn(text, trace_json)

        legacy_effects = _public_trace_effects(effects)
        self.assertEqual(legacy_effects, effects)

        coordinator = object.__new__(Coordinator)
        coordinator.world = SimpleNamespace(
            snapshot=lambda _seq=None: {'world_id': 'crisis-world-r6', 'revision': 1})
        coordinator.actors = SimpleNamespace(
            adjudicator=SimpleNamespace(trace=lambda seq=None: trace))
        coordinator.busy = False
        coordinator.stop = threading.Event()
        coordinator.error = None
        public_snapshot = coordinator.snapshot()
        snapshot_json = json.dumps(public_snapshot, ensure_ascii=False)
        for text in private_texts.values():
            self.assertNotIn(text, snapshot_json)


if __name__ == '__main__':
    unittest.main()
