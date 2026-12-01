"""Issue #4 replay/server contracts; no real browser or provider acceptance."""
from contextlib import closing
import hashlib
import http.client
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
from typing import cast
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = Path(os.environ.get('TMPDIR', 'C:/Users/We3q/AppData/Local/hermes/cache/scratch'))


class Issue4ArchiveFixture:
    def __init__(self, owner):
        self.owner = owner
        self.temp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.root = Path(self.temp.name)
        self.data = self.root / 'archive'
        self.data.mkdir()
        self.db = self.data / 'world.sqlite'
        self.manifest = self.data / 'manifest.json'
        self.world_id = str(uuid.uuid4())
        self._write_database()
        self._write_manifest()
        owner.addCleanup(self.temp.cleanup)

    @staticmethod
    def _card(values='旧值'):
        return dict(values=values, interests='关注本国', risk='谨慎', mission='维持秩序')

    def _state(self, revision, card, events):
        return {
            'world_id': self.world_id,
            'revision': revision,
            'time': (revision - 1) * 86400,
            'horizon': 90 * 86400,
            'status': 'user_paused',
            'mode': 'scripted',
            'countries': [{'id': 'country-1', 'name': '测试国', 'color': '#245f4c'}],
            'places': [{'id': 'place-1', 'name': '测试城', 'country_id': 'country-1',
                        'population': 12, 'grain': 100, 'x': 10, 'y': 20,
                        'neighbors': []}],
            'persons': [{'id': 'person-1', 'name': '测试君主', 'country_id': 'country-1',
                         'office': 'king', 'location': 'place-1', 'card': card,
                         'card_version': revision, 'card_author': 'user' if revision > 1 else 'scenario'}],
            'events': events,
            'queue': [],
            'in_transit': [],
            'ledger': {'initial': 100},
            'pathology': {},
            '_observations': {'person-1': []},
            '_messages': {'person-1': []},
            '_config': {},
            '_commands': [],
            '_queue_seq': 0,
        }

    def _write_database(self):
        first = self._state(1, self._card(), [])
        second = self._state(2, self._card('只影响后续'), [
            {'id': 'event-1', 'time': 86400, 'kind': 'card_edited',
             'text': '角色卡已由用户前向修改：values', 'person_id': 'person-1'},
        ])
        with closing(sqlite3.connect(self.db)) as db:
            db.executescript(
                'CREATE TABLE snapshots (seq INTEGER PRIMARY KEY, state TEXT NOT NULL);'
                'CREATE TABLE intents (id TEXT PRIMARY KEY, person TEXT NOT NULL, '
                'payload TEXT NOT NULL, receipt TEXT)')
            for sequence, state in ((1, first), (2, second)):
                db.execute('INSERT INTO snapshots VALUES (?, ?)',
                           (sequence, json.dumps(state, ensure_ascii=False, sort_keys=True)))
            db.commit()

    def _write_manifest(self, *, world_override=None, legacy=False):
        world = self.db.read_bytes()
        files = {'world.sqlite': hashlib.sha256(world).hexdigest()}
        for name in ('index.html', 'app.js', 'app.css'):
            files[name] = hashlib.sha256((ROOT / 'app/web' / name).read_bytes()).hexdigest()
        manifest = {'world_id': world_override or self.world_id, 'files': files}
        if not legacy:
            manifest['schema'] = 'replay-archive-v1'
        self.manifest.write_text(json.dumps(manifest, sort_keys=True), encoding='utf-8')

    def _make_wal_archive(self):
        with closing(sqlite3.connect(self.db)) as db:
            if db.execute('PRAGMA journal_mode=WAL').fetchone()[0] != 'wal':
                raise AssertionError('fixture could not enter WAL mode')
            db.commit()
            db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
            db.commit()
        for suffix in ('-wal', '-shm', '-journal'):
            sidecar = Path(str(self.db) + suffix)
            if sidecar.exists() or sidecar.is_symlink():
                sidecar.unlink()
        self._write_manifest()

    def kwargs(self, **overrides):
        values = dict(source_manifest=self.manifest, data_dir=self.data,
                      web_root=ROOT / 'app/web', nonce='issue4-test', port=0)
        values.update(overrides)
        return values


class ReplayHTTPMixin:
    def start_server(self, fixture):
        from app.replay import make_replay_server
        self.server = make_replay_server(**fixture.kwargs())
        self.thread = threading.Thread(target=self.server.serve_forever,
                                        kwargs={'poll_interval': 0.01})
        self.thread.start()
        self.addCleanup(self.stop_server)

    def stop_server(self):
        if getattr(self, 'server', None) is not None:
            self.server.shutdown()
            self.server.server_close()
        if getattr(self, 'thread', None) is not None:
            self.thread.join(5)
            self.assertFalse(self.thread.is_alive())

    def request(self, path, method='GET', body=None, headers=None):
        connection = http.client.HTTPConnection('127.0.0.1',
                                                 self.server.server_port,
                                                 timeout=5)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            raw = response.read()
            content_type = response.getheader('Content-Type', '')
            value = json.loads(raw) if raw and content_type.startswith('application/json') else raw
            return response.status, value, dict(response.getheaders())
        finally:
            connection.close()


class ReplayRouteContractTests(ReplayHTTPMixin, unittest.TestCase):
    def setUp(self):
        self.fixture = Issue4ArchiveFixture(self)

    def test_readonly_map_timeline_person_and_write_refusal(self):
        before = hashlib.sha256(self.fixture.db.read_bytes()).hexdigest()
        self.start_server(self.fixture)
        status, meta, _ = self.request('/api/meta')
        self.assertEqual(status, 200)
        self.assertTrue(meta['read_only'])
        self.assertEqual(meta['archive_schema'], 'replay-archive-v1')
        status, latest, _ = self.request('/api/state')
        self.assertEqual(status, 200)
        self.assertEqual(latest['revision'], 2)
        self.assertEqual(latest['places'][0]['id'], 'place-1')
        self.assertEqual(latest['events'][0]['kind'], 'card_edited')
        self.assertTrue(latest['runtime']['read_only'])
        status, historical, _ = self.request('/api/state?seq=1')
        self.assertEqual(status, 200)
        self.assertEqual(historical['revision'], 1)
        self.assertEqual(historical['persons'][0]['card']['values'], '旧值')
        status, person, _ = self.request('/api/person?id=person-1&seq=1')
        self.assertEqual(status, 200)
        self.assertEqual(person['person']['id'], 'person-1')
        self.assertEqual(person['person']['card']['values'], '旧值')
        status, html, _ = self.request('/')
        self.assertEqual(status, 200)
        self.assertIn(b'id="map"', html)
        self.assertIn(b'id="replay"', html)
        status, rejected, _ = self.request(
            '/api/card', 'POST', body=b'{}', headers={'Content-Type': 'application/json'})
        self.assertEqual(status, 405)
        self.assertEqual(rejected['error']['code'], 'READ_ONLY')
        self.assertEqual(hashlib.sha256(self.fixture.db.read_bytes()).hexdigest(), before)

    def test_external_archive_change_is_rejected_without_serving_new_state(self):
        self.start_server(self.fixture)
        self.fixture.db.write_bytes(self.fixture.db.read_bytes() + b'changed')
        status, body, _ = self.request('/api/state')
        self.assertEqual(status, 409)
        self.assertEqual(body['error']['code'], 'ARCHIVE_CHANGED')

    def test_valid_trace_tables_remain_readable(self):
        decision = {
            'world_id': self.fixture.world_id, 'base_revision': 1,
            'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
            'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
        }
        with closing(sqlite3.connect(self.fixture.db)) as db:
            db.executescript(
                'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
            db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                       ('intent-1', 'person-1', '{}', None))
            db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                       ('intent-1', self.fixture.world_id, 'person-1', '原话'))
            db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                       ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
            db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', (
                ('intent-1', 'proposal', 0, 1), ('intent-1', 'decision', 1, 1)))
            db.commit()
        self.fixture._write_manifest()
        self.start_server(self.fixture)
        status, state, _ = self.request('/api/state')
        self.assertEqual(status, 200)
        state = cast(dict, state)
        self.assertEqual(state['causality']['proposals'][0]['intent_id'], 'intent-1')
        self.assertEqual(state['causality']['proposals'][0]['decisions'][0]['status'], 'stale')

    def test_snapshot_read_rechecks_archive_before_serving_response(self):
        self.start_server(self.fixture)
        world = getattr(self.server, 'replay_world')
        original = world.snapshot

        def late_snapshot(seq=None):
            state = original(seq)
            Path(str(self.fixture.db) + '-wal').write_bytes(b'late snapshot change')
            return state

        with patch.object(world, 'snapshot', side_effect=late_snapshot):
            status, body, _ = self.request('/api/state')
        self.assertEqual(status, 409)
        self.assertEqual(body['error']['code'], 'ARCHIVE_CHANGED')

    def test_observe_read_rechecks_archive_before_serving_response(self):
        self.start_server(self.fixture)
        world = getattr(self.server, 'replay_world')
        original = world.observe

        def late_observe(person_id, seq=None):
            view = original(person_id, seq=seq)
            Path(str(self.fixture.db) + '-wal').write_bytes(b'late observation change')
            return view

        with patch.object(world, 'observe', side_effect=late_observe):
            status, body, _ = self.request('/api/person?id=person-1&seq=1')
        self.assertEqual(status, 409)
        self.assertEqual(body['error']['code'], 'ARCHIVE_CHANGED')

    def test_wal_archive_never_creates_or_serves_untracked_sidecars(self):
        self.fixture._make_wal_archive()
        sidecars = [Path(str(self.fixture.db) + suffix)
                    for suffix in ('-wal', '-shm', '-journal')]
        self.assertFalse(any(path.exists() or path.is_symlink() for path in sidecars))
        self.start_server(self.fixture)
        self.assertFalse(any(path.exists() or path.is_symlink() for path in sidecars))
        status, state, _ = self.request('/api/state')
        self.assertEqual(status, 200)
        self.assertEqual(state['revision'], 2)
        self.assertFalse(any(path.exists() or path.is_symlink() for path in sidecars))
        sidecars[0].write_bytes(b'late WAL state')
        status, body, _ = self.request('/api/state')
        self.assertEqual(status, 409)
        self.assertEqual(body['error']['code'], 'ARCHIVE_CHANGED')


class ReplayAdmissionContractTests(unittest.TestCase):
    def setUp(self):
        self.fixture = Issue4ArchiveFixture(self)

    def _rewrite_fixture_states(self, mutate, *, legacy=False):
        for suffix in ('-wal', '-shm', '-journal'):
            path = Path(str(self.fixture.db) + suffix)
            if path.exists() or path.is_symlink():
                path.unlink()
        if self.fixture.db.exists():
            self.fixture.db.unlink()
        self.fixture._write_database()
        with closing(sqlite3.connect(self.fixture.db)) as db:
            rows = db.execute('SELECT seq,state FROM snapshots').fetchall()
            for sequence, raw in rows:
                state = json.loads(raw)
                mutate(state)
                db.execute('UPDATE snapshots SET state=? WHERE seq=?',
                           (json.dumps(state, ensure_ascii=False, sort_keys=True), sequence))
            db.commit()
        self.fixture._write_manifest(legacy=legacy)

    def _rewrite_fixture_states_by_sequence(self, mutate, *, legacy=False):
        for suffix in ('-wal', '-shm', '-journal'):
            path = Path(str(self.fixture.db) + suffix)
            if path.exists() or path.is_symlink():
                path.unlink()
        if self.fixture.db.exists():
            self.fixture.db.unlink()
        self.fixture._write_database()
        with closing(sqlite3.connect(self.fixture.db)) as db:
            rows = db.execute('SELECT seq,state FROM snapshots').fetchall()
            for sequence, raw in rows:
                state = json.loads(raw)
                mutate(state, sequence)
                db.execute('UPDATE snapshots SET state=? WHERE seq=?',
                           (json.dumps(state, ensure_ascii=False, sort_keys=True), sequence))
            db.commit()
        self.fixture._write_manifest(legacy=legacy)

    def test_invalid_and_incompatible_archives_refuse_before_service(self):
        from app.replay import make_replay_server
        original = json.loads(self.fixture.manifest.read_text(encoding='utf-8'))
        broken = dict(original)
        broken['files'] = dict(original['files'], **{'app.js': '0' * 64})
        self.fixture.manifest.write_text(json.dumps(broken), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'SOURCE_MISMATCH'):
            make_replay_server(**self.fixture.kwargs())
        self.fixture.manifest.write_text(json.dumps(original), encoding='utf-8')
        with closing(sqlite3.connect(self.fixture.db)) as db:
            db.execute('DROP TABLE snapshots')
            db.commit()
        self.fixture._write_manifest()
        with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
            make_replay_server(**self.fixture.kwargs())

    def test_admission_rejects_world_bytes_changed_after_validation(self):
        from app.replay_archive import ReplayArchive
        import app.replay_archive as replay_archive

        original_validate = replay_archive._validate_database

        def validate_then_mutate(path, world_id, *, strict, immutable=False):
            original_validate(path, world_id, strict=strict, immutable=immutable)
            path.write_bytes(path.read_bytes() + b'unattested admission mutation')

        with patch.object(replay_archive, '_validate_database', side_effect=validate_then_mutate):
            with self.assertRaisesRegex(ValueError, 'SOURCE_MISMATCH'):
                ReplayArchive.open(self.fixture.manifest, self.fixture.data, ROOT / 'app/web')

    def test_strict_archive_requires_every_observe_person_field_before_startup(self):
        from app.replay import make_replay_server
        for field in ('id', 'name', 'country_id', 'office', 'location', 'card'):
            with self.subTest(field=field):
                for suffix in ('-wal', '-shm', '-journal'):
                    path = Path(str(self.fixture.db) + suffix)
                    if path.exists() or path.is_symlink():
                        path.unlink()
                if self.fixture.db.exists():
                    self.fixture.db.unlink()
                self.fixture._write_database()
                with closing(sqlite3.connect(self.fixture.db)) as db:
                    rows = db.execute('SELECT seq,state FROM snapshots').fetchall()
                    for sequence, raw in rows:
                        state = json.loads(raw)
                        state['persons'][0].pop(field, None)
                        db.execute('UPDATE snapshots SET state=? WHERE seq=?',
                                   (json.dumps(state, ensure_ascii=False, sort_keys=True), sequence))
                    db.commit()
                self.fixture._write_manifest()
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

    def test_legacy_archive_requires_every_observe_person_field_before_startup(self):
        from app.replay import make_replay_server
        for field in ('id', 'name', 'country_id', 'office', 'location', 'card'):
            with self.subTest(field=field):
                for suffix in ('-wal', '-shm', '-journal'):
                    path = Path(str(self.fixture.db) + suffix)
                    if path.exists() or path.is_symlink():
                        path.unlink()
                if self.fixture.db.exists():
                    self.fixture.db.unlink()
                self.fixture._write_database()
                with closing(sqlite3.connect(self.fixture.db)) as db:
                    rows = db.execute('SELECT seq,state FROM snapshots').fetchall()
                    for sequence, raw in rows:
                        state = json.loads(raw)
                        state['persons'][0].pop(field, None)
                        db.execute('UPDATE snapshots SET state=? WHERE seq=?',
                                   (json.dumps(state, ensure_ascii=False, sort_keys=True), sequence))
                    db.commit()
                self.fixture._write_manifest(legacy=True)
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

    def test_shared_route_state_validation_rejects_legacy_missing_time_before_ready(self):
        from app.replay import make_replay_server
        self._rewrite_fixture_states(lambda state: state.pop('time'), legacy=True)
        with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
            make_replay_server(**self.fixture.kwargs())

    def test_trace_tables_require_route_columns_and_joined_rows_before_ready(self):
        from app.replay import make_replay_server
        with closing(sqlite3.connect(self.fixture.db)) as db:
            db.executescript(
                'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT);'
                'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER);')
            db.commit()
        self.fixture._write_manifest()
        with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
            make_replay_server(**self.fixture.kwargs())

        self.fixture = Issue4ArchiveFixture(self)
        with closing(sqlite3.connect(self.fixture.db)) as db:
            db.executescript(
                'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
            db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                       ('intent-1', self.fixture.world_id, 'person-1', '原话'))
            db.execute('INSERT INTO dm_timeline VALUES (?,?,?,?)',
                       ('intent-1', 'proposal', 0, 1))
            db.execute('INSERT INTO dm_timeline VALUES (?,?,?,?)',
                       ('intent-1', 'decision', 1, 1))
            db.commit()
        self.fixture._write_manifest()
        with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
            make_replay_server(**self.fixture.kwargs())

    def test_uncommitted_future_base_decision_is_rejected_before_state_render(self):
        from app.replay import make_replay_server
        decision = {
            'world_id': self.fixture.world_id, 'base_revision': 999,
            'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
            'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
        }
        with closing(sqlite3.connect(self.fixture.db)) as db:
            db.executescript(
                'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
            db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                       ('intent-1', 'person-1', '{}', None))
            db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                       ('intent-1', self.fixture.world_id, 'person-1', '原话'))
            db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                       ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
            db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', (
                ('intent-1', 'proposal', 0, 1),
                ('intent-1', 'decision', 1, 1)))
            db.commit()
        self.fixture._write_manifest()
        with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
            make_replay_server(**self.fixture.kwargs())

    def test_committed_trace_receipts_require_effect_and_exact_identity_before_ready(self):
        from app.replay import make_replay_server
        decision = {
            'world_id': self.fixture.world_id, 'base_revision': 1,
            'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
            'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
        }

        def install(receipt):
            with closing(sqlite3.connect(self.fixture.db)) as db:
                db.executescript(
                    'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                    'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                    'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
                db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                           ('intent-1', 'person-1', '{}', json.dumps(receipt, ensure_ascii=False)))
                db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                           ('intent-1', self.fixture.world_id, 'person-1', '原话'))
                db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                           ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
                db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', (
                    ('intent-1', 'proposal', 0, 1),
                    ('intent-1', 'decision', 1, 1),
                    ('intent-1', 'commit', 1, 1)))
                db.commit()
            self.fixture._write_manifest()

        cases = (
            ('missing effect', lambda receipt: receipt.pop('effect')),
            ('missing identity', lambda receipt: receipt.pop('person_id')),
            ('missing status', lambda receipt: receipt.pop('status')),
            ('bogus status', lambda receipt: receipt.update(status='bogus')),
            ('non-terminal status', lambda receipt: receipt.update(status='prepared')),
        )
        for label, mutate in cases:
            with self.subTest(case=label):
                self.fixture = Issue4ArchiveFixture(self)
                receipt = {
                    'world_id': self.fixture.world_id,
                    'person_id': 'person-1', 'intent_id': 'intent-1',
                    'status': 'committed',
                    'decision_version': 1, 'time': 0,
                    'effect': {'effects': [{'action': 'wait'}]},
                }
                mutate(receipt)
                install(receipt)
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

    def test_every_queue_entry_requires_trace_consumable_shape_before_ready(self):
        from app.replay import make_replay_server
        cases = (
            ('null queue entry', [None]),
            ('empty queue entry', [{}]),
            ('missing queue kind', [{'id': 'q-1', 'seq': 1, 'at': 0}]),
        )
        for legacy in (False, True):
            for label, queue in cases:
                with self.subTest(legacy=legacy, case=label):
                    self._rewrite_fixture_states(
                        lambda state, queue=queue: state.update(queue=queue),
                        legacy=legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())

    def test_legacy_due_bearing_committed_trace_requires_queue_before_ready(self):
        from app.replay import make_replay_server
        self._rewrite_fixture_states(lambda state: state.pop('queue'), legacy=True)
        decision = {
            'world_id': self.fixture.world_id, 'base_revision': 1,
            'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
            'costs': [], 'benefits': [],
            'effects': [{'action': 'investigate', 'due': 86400}],
        }
        receipt = {
            'world_id': self.fixture.world_id, 'person_id': 'person-1',
            'intent_id': 'intent-1', 'status': 'committed',
            'decision_version': 1, 'time': 0,
            'effect': {'effects': [{'action': 'investigate', 'due': 86400}]},
        }
        with closing(sqlite3.connect(self.fixture.db)) as db:
            db.executescript(
                'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
            db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                       ('intent-1', 'person-1', '{}', json.dumps(receipt, ensure_ascii=False)))
            db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                       ('intent-1', self.fixture.world_id, 'person-1', '原话'))
            db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                       ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
            db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', (
                ('intent-1', 'proposal', 0, 1),
                ('intent-1', 'decision', 1, 1),
                ('intent-1', 'commit', 1, 2)))
            db.commit()
        self.fixture._write_manifest(legacy=True)
        with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
            make_replay_server(**self.fixture.kwargs())

    def test_trace_rows_require_causal_visibility_and_latest_version_before_ready(self):
        from app.replay import make_replay_server

        def install(decisions, timeline, receipt_version=1):
            decision = decisions[0][2]
            receipt = {
                'world_id': self.fixture.world_id, 'person_id': 'person-1',
                'intent_id': 'intent-1', 'status': 'committed',
                'decision_version': receipt_version,
                'time': 0, 'effect': {'effects': [{'action': 'wait'}]},
            }
            with closing(sqlite3.connect(self.fixture.db)) as db:
                db.executescript(
                    'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                    'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                    'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
                db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                           ('intent-1', 'person-1', '{}', json.dumps(receipt, ensure_ascii=False)))
                db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                           ('intent-1', self.fixture.world_id, 'person-1', '原话'))
                db.executemany(
                    'INSERT INTO dm_decisions VALUES (?,?,?)',
                    [(intent_id, version, json.dumps(data, ensure_ascii=False))
                     for intent_id, version, data in decisions])
                db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', timeline)
                db.commit()
            self.fixture._write_manifest()

        def decision(version=1):
            return {
                'world_id': self.fixture.world_id, 'base_revision': 1,
                'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
                'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
            }

        cases = (
            ('commit same revision as decision',
             [("intent-1", 1, decision())],
             [('intent-1', 'proposal', 0, 1),
              ('intent-1', 'decision', 1, 2),
              ('intent-1', 'commit', 1, 2)], 1),
            ('commit before visible decision',
             [("intent-1", 1, decision())],
             [('intent-1', 'proposal', 0, 1),
              ('intent-1', 'decision', 1, 2),
              ('intent-1', 'commit', 1, 1)], 1),
            ('commit references stale decision version',
             [("intent-1", 1, decision()),
              ("intent-1", 2, {**decision(), 'base_revision': 2})],
             [('intent-1', 'proposal', 0, 1),
              ('intent-1', 'decision', 1, 1),
              ('intent-1', 'decision', 2, 2),
              ('intent-1', 'commit', 1, 2)], 1),
            ('future base for visible commit',
             [("intent-1", 1, {**decision(), 'base_revision': 2})],
             [('intent-1', 'proposal', 0, 1),
              ('intent-1', 'decision', 1, 1),
              ('intent-1', 'commit', 1, 2)], 1),
        )
        for label, decisions, timeline, receipt_version in cases:
            with self.subTest(case=label):
                self.fixture = Issue4ArchiveFixture(self)
                install(decisions, timeline, receipt_version)
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

        with self.subTest(case='causally ordered commit remains readable'):
            self.fixture = Issue4ArchiveFixture(self)
            install(
                [('intent-1', 1, decision())],
                [('intent-1', 'proposal', 0, 1),
                 ('intent-1', 'decision', 1, 1),
                 ('intent-1', 'commit', 1, 2)],
                1)
            server = make_replay_server(**self.fixture.kwargs())
            server.server_close()

        with self.subTest(case='stale base at unrelated later commit revision'):
            self.fixture = Issue4ArchiveFixture(self)
            decision_data = decision()
            receipt = {
                'world_id': self.fixture.world_id, 'person_id': 'person-1',
                'intent_id': 'intent-1', 'status': 'committed',
                'decision_version': 1,
                'time': 0, 'effect': {'effects': [{'action': 'wait'}]},
            }
            with closing(sqlite3.connect(self.fixture.db)) as db:
                state = json.loads(db.execute(
                    'SELECT state FROM snapshots WHERE seq=2').fetchone()[0])
                state['revision'] = 3
                state['time'] = 2 * 86400
                db.execute('INSERT INTO snapshots VALUES (?,?)', (
                    3, json.dumps(state, ensure_ascii=False, sort_keys=True)))
                db.executescript(
                    'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                    'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                    'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
                db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                           ('intent-1', 'person-1', '{}', json.dumps(receipt, ensure_ascii=False)))
                db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                           ('intent-1', self.fixture.world_id, 'person-1', '原话'))
                db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                           ('intent-1', 1, json.dumps(decision_data, ensure_ascii=False)))
                db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', (
                    ('intent-1', 'proposal', 0, 1),
                    ('intent-1', 'decision', 1, 1),
                    ('intent-1', 'commit', 1, 3)))
                db.commit()
            self.fixture._write_manifest()
            with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                make_replay_server(**self.fixture.kwargs())

    def test_place_ids_cannot_be_replaced_after_genesis(self):
        from app.replay import make_replay_server

        self._rewrite_fixture_states_by_sequence(
            lambda state, sequence: (
                state['places'][0].update(id='place-replaced'),
                state['persons'][0].update(location='place-replaced'))
            if sequence == 2 else None)
        with closing(sqlite3.connect(self.fixture.db)) as db:
            db.executescript(
                'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
            decision = {
                'world_id': self.fixture.world_id, 'base_revision': 1,
                'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
                'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
            }
            receipt = {
                'world_id': self.fixture.world_id, 'person_id': 'person-1',
                'intent_id': 'intent-1', 'status': 'committed',
                'decision_version': 1, 'time': 0,
                'effect': {'effects': [{'action': 'wait'}]},
            }
            db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                       ('intent-1', 'person-1', '{}', json.dumps(receipt, ensure_ascii=False)))
            db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                       ('intent-1', self.fixture.world_id, 'person-1', '原话'))
            db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                       ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
            db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', (
                ('intent-1', 'proposal', 0, 1),
                ('intent-1', 'decision', 1, 1),
                ('intent-1', 'commit', 1, 2)))
            db.commit()
        self.fixture._write_manifest()
        with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
            make_replay_server(**self.fixture.kwargs())

    def test_durable_dm_rows_require_connected_intents_and_timeline_before_ready(self):
        from app.replay import make_replay_server

        def decision_for_fixture():
            return {
                'world_id': self.fixture.world_id, 'base_revision': 1,
                'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
                'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
            }

        def install(case):
            decision = decision_for_fixture()
            with closing(sqlite3.connect(self.fixture.db)) as db:
                db.executescript(
                    'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                    'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                    'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
                if case != 'missing intent':
                    db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                               ('intent-1', 'person-1', '{}', None))
                db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                           ('intent-1', self.fixture.world_id, 'person-1', '原话'))
                if case != 'missing proposal timeline':
                    db.execute('INSERT INTO dm_timeline VALUES (?,?,?,?)',
                               ('intent-1', 'proposal', 0, 1))
                if case == 'missing decision timeline':
                    db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                               ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
                db.commit()
            self.fixture._write_manifest()

        cases = ('missing intent', 'missing proposal timeline', 'missing decision timeline')
        for label in cases:
            with self.subTest(case=label):
                self.fixture = Issue4ArchiveFixture(self)
                install(label)
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

        with self.subTest(case='decision without proposal'):
            self.fixture = Issue4ArchiveFixture(self)
            decision = decision_for_fixture()
            with closing(sqlite3.connect(self.fixture.db)) as db:
                db.executescript(
                    'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                    'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                    'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
                db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                           ('intent-1', 'person-1', '{}', None))
                db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                           ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
                db.execute('INSERT INTO dm_timeline VALUES (?,?,?,?)',
                           ('intent-1', 'decision', 1, 1))
                db.commit()
            self.fixture._write_manifest()
            with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                make_replay_server(**self.fixture.kwargs())

    def test_trace_decisions_match_record_cardinalities_and_item_shapes(self):
        from app.replay import make_replay_server

        def install(decision):
            with closing(sqlite3.connect(self.fixture.db)) as db:
                db.executescript(
                    'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                    'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                    'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
                db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                           ('intent-1', 'person-1', '{}', None))
                db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                           ('intent-1', self.fixture.world_id, 'person-1', '原话'))
                db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                           ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
                db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', (
                    ('intent-1', 'proposal', 0, 1), ('intent-1', 'decision', 1, 1)))
                db.commit()
            self.fixture._write_manifest()

        cases = (
            ('empty effects', lambda decision: decision.update(effects=[])),
            ('nine costs', lambda decision: decision.update(costs=['费用'] * 9)),
            ('nine benefits', lambda decision: decision.update(benefits=['收益'] * 9)),
            ('non-object effect', lambda decision: decision.update(effects=[None])),
            ('extra decision field', lambda decision: decision.update(extra='不属于producer字段')),
        )
        for label, mutate in cases:
            with self.subTest(case=label):
                self.fixture = Issue4ArchiveFixture(self)
                decision = {
                    'world_id': self.fixture.world_id, 'base_revision': 1,
                    'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
                    'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
                }
                mutate(decision)
                install(decision)
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

    def test_military_state_mirrors_config_rules_and_version_before_ready(self):
        from app.replay import make_replay_server
        declaration = {
            'version': 'p08-standing-armies-v1',
            'assumptions': '合成军事规则',
            'armies': [{
                'id': 'army-1', 'name': '测试军', 'country_id': 'country-1',
                'location': 'place-1', 'strength': 10, 'grain': 0,
            }],
        }

        def add_military(state, contradiction):
            state['_config']['military'] = declaration
            state['military'] = {
                'version': declaration['version'],
                'rules': dict(declaration),
                'control': {'place-1': 'country-1'},
                'armies': [{**declaration['armies'][0], 'stance': 'field', 'journey': None}],
                'records': [],
            }
            if contradiction == 'version':
                state['military']['version'] = 'p08-contradictory-version'
            elif contradiction == 'rules':
                state['military']['rules']['assumptions'] = '矛盾规则镜像'

        for legacy in (False, True):
            for contradiction in ('version', 'rules'):
                with self.subTest(legacy=legacy, contradiction=contradiction):
                    self._rewrite_fixture_states(
                        lambda state, contradiction=contradiction: add_military(state, contradiction),
                        legacy=legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())

    def test_military_mirror_cannot_activate_after_genesis(self):
        from app.replay import make_replay_server
        declaration = {
            'version': 'p08-standing-armies-v1',
            'assumptions': '合成军事规则',
            'armies': [{
                'id': 'army-1', 'name': '测试军', 'country_id': 'country-1',
                'location': 'place-1', 'strength': 10, 'grain': 0,
            }],
        }

        def activate_late(state, sequence):
            if sequence != 2:
                return
            state['_config']['military'] = declaration
            state['military'] = {
                'version': declaration['version'],
                'rules': dict(declaration),
                'control': {'place-1': 'country-1'},
                'armies': [{**declaration['armies'][0], 'stance': 'field', 'journey': None}],
                'records': [],
            }

        self._rewrite_fixture_states_by_sequence(activate_late)
        with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
            make_replay_server(**self.fixture.kwargs())

    def test_crisis_overlay_requires_messages_and_private_reference_integrity(self):
        from app.crisis import crisis_digest
        from app.replay import make_replay_server

        declaration = {
            'version': 'p10-crisis-episode-v1', 'assumptions': '合成危机规则',
            'episode_id': 'episode-1', 'seed': 1, 'country_ids': ['country-1'],
            'decision_timeout_seconds': 10, 'extinction_policy': 'all-offices-vacant',
            'stimuli': [],
        }
        config_countries = [{
            'id': 'country-1',
            'positions': [{'person_id': 'person-1'}, {'person_id': 'person-2'}],
        }]

        def crisis_ledger(messages):
            return {
                'version': declaration['version'], 'episode_id': declaration['episode_id'],
                'seed': declaration['seed'], 'rules_sha256': crisis_digest(declaration),
                'country_ids': ['country-1'], 'ordinal': 0,
                'country_status': {'country-1': 'active'}, 'messages': messages,
                'commands': [], 'responses': [], 'failures': [], 'artifacts': [],
                'inheritances': [], 'transitions': [],
            }

        def configure_common(state):
            state['_config'] = {
                'countries': config_countries,
                'crisis_episode': declaration,
            }

        with self.subTest(case='messages null'):
            self._rewrite_fixture_states(
                lambda state: (
                    configure_common(state),
                    state.update(_crisis=crisis_ledger(None), _crisis_payloads={})) )
            with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                make_replay_server(**self.fixture.kwargs())

        with self.subTest(case='private message points at the wrong crisis row'):
            def configure_bad_reference(state):
                configure_common(state)
                state['persons'].append({
                    'id': 'person-2', 'name': '测试副手', 'country_id': 'country-1',
                    'office': 'finance', 'location': 'place-1',
                    'card': Issue4ArchiveFixture._card('副手'),
                    'card_version': 1, 'card_author': 'scenario',
                })
                state['_observations']['person-2'] = []
                state['_messages']['person-2'] = [{
                    'id': 'private-wrong-id', 'time': 0, 'from': 'person-1',
                    'text': 'redacted crisis text',
                    'crisis_message_id': 'crisis-message-1',
                }]
                message = {
                    'id': 'crisis-message-1', 'stimulus_id': None, 'intent_id': None,
                    'sender_person_id': 'person-1', 'recipient_person_id': 'person-2',
                    'sender_country_id': 'country-1', 'recipient_country_id': 'country-1',
                    'visibility': 'recipient', 'status': 'delivered',
                    'message_time': 0, 'due_at': 10, 'destination': 'place-1',
                    'command_id': None, 'response_id': None, 'delivered_at': 0,
                    'decision_due_at': 20, 'terminal_reason': None,
                    'resolved_revision': None, 'cause_ref': {},
                }
                state.update(
                    _crisis=crisis_ledger([message]),
                    _crisis_payloads={'crisis-message-1': 'redacted crisis text'})

            self._rewrite_fixture_states(configure_bad_reference)
            with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                make_replay_server(**self.fixture.kwargs())

    def test_crisis_delivery_inverse_and_status_consistency_before_ready(self):
        from app.crisis import crisis_digest
        from app.replay import make_replay_server

        declaration = {
            'version': 'p10-crisis-episode-v1', 'assumptions': '合成危机规则',
            'episode_id': 'episode-1', 'seed': 1, 'country_ids': ['country-1'],
            'decision_timeout_seconds': 10, 'extinction_policy': 'all-offices-vacant',
            'stimuli': [],
        }
        config_countries = [{
            'id': 'country-1',
            'positions': [{'person_id': 'person-1'}, {'person_id': 'person-2'}],
        }]

        def crisis_ledger(messages, responses=None):
            return {
                'version': declaration['version'], 'episode_id': declaration['episode_id'],
                'seed': declaration['seed'], 'rules_sha256': crisis_digest(declaration),
                'country_ids': ['country-1'], 'ordinal': 0,
                'country_status': {'country-1': 'active'}, 'messages': messages,
                'commands': [], 'responses': responses or [], 'failures': [], 'artifacts': [],
                'inheritances': [], 'transitions': [],
            }

        def configure(state, status, with_private):
            state['_config'] = {
                'countries': config_countries,
                'crisis_episode': declaration,
            }
            state['persons'].append({
                'id': 'person-2', 'name': '测试副手', 'country_id': 'country-1',
                'office': 'finance', 'location': 'place-1',
                'card': Issue4ArchiveFixture._card('副手'),
                'card_version': 1, 'card_author': 'scenario',
            })
            state['_observations']['person-2'] = []
            state['_messages']['person-2'] = []
            delivered = status in ('delivered', 'responded')
            message = {
                'id': 'crisis-message-1', 'stimulus_id': None, 'intent_id': None,
                'sender_person_id': 'person-1', 'recipient_person_id': 'person-2',
                'sender_country_id': 'country-1', 'recipient_country_id': 'country-1',
                'visibility': 'recipient', 'status': status,
                'message_time': 0, 'due_at': 10, 'destination': 'place-1',
                'command_id': None, 'response_id': 'response-1' if status == 'responded' else None,
                'delivered_at': 0 if delivered else None,
                'decision_due_at': 20 if delivered else None, 'terminal_reason': None,
                'resolved_revision': None, 'cause_ref': {},
            }
            if with_private:
                state['_messages']['person-2'].append({
                    'id': message['id'], 'time': 0, 'from': 'person-1',
                    'text': 'redacted crisis text', 'crisis_message_id': message['id'],
                })
            responses = ([{'id': 'response-1', 'message_id': message['id']}]
                         if status == 'responded' else [])
            state.update(
                _crisis=crisis_ledger([message], responses),
                _crisis_payloads={'crisis-message-1': 'redacted crisis text'})

        cases = (
            ('delivered crisis message without private row', 'delivered', False),
            ('responded crisis message without private row', 'responded', False),
            ('scheduled private row rendered as delivered', 'scheduled', True),
            ('sent private row rendered as delivered', 'sent', True),
        )
        for label, status, with_private in cases:
            with self.subTest(case=label):
                self._rewrite_fixture_states(
                    lambda state, status=status, with_private=with_private:
                    configure(state, status, with_private))
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

        with self.subTest(case='delivered crisis message with its private row remains readable'):
            self._rewrite_fixture_states(
                lambda state: configure(state, 'delivered', True))
            server = make_replay_server(**self.fixture.kwargs())
            server.server_close()

        extra_cases = (
            ('untagged scheduled private row', 'scheduled', True,
             lambda state: state['_messages']['person-2'][0].pop('crisis_message_id')),
            ('untagged sent private row', 'sent', True,
             lambda state: state['_messages']['person-2'][0].pop('crisis_message_id')),
            ('responded message without response id', 'responded', True,
             lambda state: state['_crisis']['messages'][0].update(response_id=None)),
            ('responded message linked to another response', 'responded', True,
             lambda state: state['_crisis']['responses'][0].update(
                 message_id='crisis-message-other')),
            ('delivered message references a response', 'delivered', True,
             lambda state: (
                 state['_crisis']['messages'][0].update(response_id='response-1'),
                 state['_crisis']['responses'].append({
                     'id': 'response-1', 'message_id': 'crisis-message-1'}))),
        )
        for label, status, with_private, mutate in extra_cases:
            with self.subTest(case=label):
                self._rewrite_fixture_states(
                    lambda state, status=status, with_private=with_private, mutate=mutate:
                    (configure(state, status, with_private), mutate(state)))
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

    def test_auxiliary_observation_state_refuses_missing_config_and_military(self):
        from app.replay import make_replay_server
        cases = (
            ('missing config', lambda state: state.pop('_config')),
            ('malformed military', lambda state: state.update(military={'armies': [None]})),
        )
        for label, mutate in cases:
            with self.subTest(case=label):
                self._rewrite_fixture_states(mutate)
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

    def test_legacy_archive_requires_status_before_ready(self):
        from app.replay import make_replay_server
        self._rewrite_fixture_states(lambda state: state.pop('status'), legacy=True)
        with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
            make_replay_server(**self.fixture.kwargs())

    def test_strict_and_legacy_archives_reject_malformed_public_rendering_collections(self):
        from app.replay import make_replay_server
        cases = (
            ('null event', lambda state: state.update(events=[None])),
            ('empty event', lambda state: state.update(events=[{}])),
            ('null edge', lambda state: state.update(edges=[None])),
            ('empty edge', lambda state: state.update(edges=[{}])),
        )
        for legacy in (False, True):
            for label, mutate in cases:
                with self.subTest(legacy=legacy, case=label):
                    self._rewrite_fixture_states(mutate, legacy=legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())

    def test_strict_and_legacy_archives_reject_arbitrary_size_numbers_before_ready(self):
        from app.replay import make_replay_server
        for legacy in (False, True):
            with self.subTest(legacy=legacy):
                self._rewrite_fixture_states(
                    lambda state: state['places'][0].update(population=10 ** 1000),
                    legacy=legacy)
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

    def test_strict_and_legacy_archives_reject_unknown_topology_place_ids_before_ready(self):
        from app.replay import make_replay_server
        cases = (
            ('unknown neighbor string',
             lambda state: state['places'][0].update(neighbors=['missing-place'])),
            ('unknown neighbor object',
             lambda state: state['places'][0].update(neighbors=[{'to': 'missing-place'}])),
            ('unknown edge list endpoint',
             lambda state: state.update(edges=[['place-1', 'missing-place']])),
            ('unknown edge object endpoint',
             lambda state: state.update(edges=[{
                 'from': 'place-1', 'to': 'missing-place'}])),
        )
        for legacy in (False, True):
            for label, mutate in cases:
                with self.subTest(legacy=legacy, case=label):
                    self._rewrite_fixture_states(mutate, legacy=legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())

    def test_default_writer_archive_with_canonical_neighbor_refs_replays(self):
        from app.replay import make_replay_server
        from app.world import WorldStore

        with tempfile.TemporaryDirectory(dir=SCRATCH) as temporary:
            root = Path(temporary)
            writer_path = root / 'writer.sqlite'
            writer = WorldStore(writer_path)
            written = writer.initialize()
            source_state = writer.snapshot()
            local_place_ids = {place['id'] for place in source_state['places']}
            neighbor_refs = {
                neighbor['to'] if isinstance(neighbor, dict) else neighbor
                for place in source_state['places']
                for neighbor in place['neighbors']
            }
            self.assertTrue(neighbor_refs - local_place_ids)

            archive = root / 'archive'
            archive.mkdir()
            archived_world = archive / 'world.sqlite'
            shutil.copy2(writer_path, archived_world)
            files = {'world.sqlite': hashlib.sha256(
                archived_world.read_bytes()).hexdigest()}
            for name in ('index.html', 'app.js', 'app.css'):
                files[name] = hashlib.sha256(
                    (ROOT / 'app/web' / name).read_bytes()).hexdigest()
            manifest = archive / 'manifest.json'
            manifest.write_text(json.dumps({
                'schema': 'replay-archive-v1',
                'world_id': written['world_id'],
                'files': files,
            }, sort_keys=True), encoding='utf-8')

            server = make_replay_server(
                source_manifest=manifest, data_dir=archive,
                web_root=ROOT / 'app/web', nonce='writer-r15', port=0)
            try:
                replayed = server.replay_world.snapshot()
                self.assertEqual(replayed['world_id'], written['world_id'])
                self.assertEqual(
                    {place['id'] for place in replayed['places']},
                    local_place_ids)
                self.assertTrue(neighbor_refs - local_place_ids)
            finally:
                server.server_close()

    def test_strict_and_legacy_archives_reject_malformed_economy_trace_inputs_before_ready(self):
        from app.replay import make_replay_server

        units = {'grain': 'grain_unit', 'iron': 'iron_unit'}
        materials = {'place-1': {'iron': 0}}
        cases = (
            ('units collection', lambda state: state.update(
                economy={'units': [], 'materials': {}, 'tasks': []})),
            ('materials entry', lambda state: state.update(
                economy={'units': units, 'materials': {'place-1': {}}, 'tasks': []})),
            ('tasks entry', lambda state: state.update(
                economy={'units': units, 'materials': materials, 'tasks': [{}]})),
        )

        def install_trace(legacy):
            decision = {
                'world_id': self.fixture.world_id, 'base_revision': 1,
                'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
                'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
            }
            receipt = {
                'world_id': self.fixture.world_id, 'person_id': 'person-1',
                'intent_id': 'intent-1', 'status': 'committed',
                'decision_version': 1, 'time': 0,
                'effect': {'effects': [{'action': 'wait'}]},
            }
            with closing(sqlite3.connect(self.fixture.db)) as db:
                db.executescript(
                    'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                    'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                    'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
                db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                           ('intent-1', 'person-1', '{}', json.dumps(receipt, ensure_ascii=False)))
                db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                           ('intent-1', self.fixture.world_id, 'person-1', '原话'))
                db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                           ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
                db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', (
                    ('intent-1', 'proposal', 0, 1),
                    ('intent-1', 'decision', 1, 1),
                    ('intent-1', 'commit', 1, 2)))
                db.commit()
            self.fixture._write_manifest(legacy=legacy)

        for legacy in (False, True):
            for label, mutate in cases:
                with self.subTest(legacy=legacy, case=label):
                    self._rewrite_fixture_states(mutate, legacy=legacy)
                    install_trace(legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())

    def test_strict_and_legacy_economy_resource_schema_stays_stable_before_trace(self):
        from app.replay import make_replay_server

        def economy(resources):
            units = {'grain': 'grain_unit'}
            units.update({resource: resource + '_unit' for resource in resources})
            return {
                'units': units,
                'materials': {'place-1': {resource: 0 for resource in resources}},
                'tasks': [],
            }

        def install_trace(legacy):
            decision = {
                'world_id': self.fixture.world_id, 'base_revision': 1,
                'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
                'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
            }
            receipt = {
                'world_id': self.fixture.world_id, 'person_id': 'person-1',
                'intent_id': 'intent-1', 'status': 'committed',
                'decision_version': 1, 'time': 0,
                'effect': {'effects': [{'action': 'wait'}]},
            }
            with closing(sqlite3.connect(self.fixture.db)) as db:
                db.executescript(
                    'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                    'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                    'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
                db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                           ('intent-1', 'person-1', '{}', json.dumps(receipt, ensure_ascii=False)))
                db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                           ('intent-1', self.fixture.world_id, 'person-1', '原话'))
                db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                           ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
                db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', (
                    ('intent-1', 'proposal', 0, 1),
                    ('intent-1', 'decision', 1, 1),
                    ('intent-1', 'commit', 1, 2)))
                db.commit()
            self.fixture._write_manifest(legacy=legacy)

        cases = (
            ('later resource added', ('iron',), ('iron', 'copper')),
            ('later resource removed', ('iron', 'copper'), ('iron',)),
        )
        for legacy in (False, True):
            for label, initial, later in cases:
                with self.subTest(legacy=legacy, case=label):
                    self.fixture = Issue4ArchiveFixture(self)
                    self._rewrite_fixture_states_by_sequence(
                        lambda state, sequence, initial=initial, later=later:
                        state.update(economy=economy(initial if sequence == 1 else later)))
                    install_trace(legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())

    def test_strict_and_legacy_economy_quantities_match_producer_bounds_before_trace(self):
        from app.replay import make_replay_server

        def economy(*, material_value=0, reserved_value=None):
            tasks = []
            if reserved_value is not None:
                tasks = [
                    {'status': 'pending', 'place_id': 'place-1',
                     'reserved_inputs': {'iron': reserved_value}},
                    {'status': 'pending', 'place_id': 'place-1',
                     'reserved_inputs': {'iron': reserved_value}},
                ]
            return {
                'units': {'grain': 'grain_unit', 'iron': 'iron_unit'},
                'materials': {'place-1': {'iron': material_value}},
                'tasks': tasks,
            }

        def install_trace(legacy):
            decision = {
                'world_id': self.fixture.world_id, 'base_revision': 1,
                'ruling': '成功', 'reason': '合成理由', 'goal': '合成目标',
                'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
            }
            receipt = {
                'world_id': self.fixture.world_id, 'person_id': 'person-1',
                'intent_id': 'intent-1', 'status': 'committed',
                'decision_version': 1, 'time': 0,
                'effect': {'effects': [{'action': 'wait'}]},
            }
            with closing(sqlite3.connect(self.fixture.db)) as db:
                db.executescript(
                    'CREATE TABLE dm_proposals (intent_id TEXT, world_id TEXT, person_id TEXT, text TEXT);'
                    'CREATE TABLE dm_decisions (intent_id TEXT, version INTEGER, data TEXT);'
                    'CREATE TABLE dm_timeline (intent_id TEXT, kind TEXT, version INTEGER, visible_from INTEGER);')
                db.execute('INSERT INTO intents VALUES (?,?,?,?)',
                           ('intent-1', 'person-1', '{}', json.dumps(receipt, ensure_ascii=False)))
                db.execute('INSERT INTO dm_proposals VALUES (?,?,?,?)',
                           ('intent-1', self.fixture.world_id, 'person-1', '原话'))
                db.execute('INSERT INTO dm_decisions VALUES (?,?,?)',
                           ('intent-1', 1, json.dumps(decision, ensure_ascii=False)))
                db.executemany('INSERT INTO dm_timeline VALUES (?,?,?,?)', (
                    ('intent-1', 'proposal', 0, 1),
                    ('intent-1', 'decision', 1, 1),
                    ('intent-1', 'commit', 1, 2)))
                db.commit()
            self.fixture._write_manifest(legacy=legacy)

        cases = (
            ('material huge float', lambda: economy(material_value=1e308)),
            ('reserved huge float', lambda: economy(reserved_value=1e308)),
            ('material above producer maximum', lambda: economy(material_value=2**63)),
            ('reserved above producer maximum', lambda: economy(reserved_value=2**63)),
        )
        for legacy in (False, True):
            for label, build in cases:
                with self.subTest(legacy=legacy, case=label):
                    self.fixture = Issue4ArchiveFixture(self)
                    self._rewrite_fixture_states(
                        lambda state, build=build: state.update(economy=build()),
                        legacy=legacy)
                    install_trace(legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())

    def test_strict_and_legacy_archive_require_private_maps_before_startup(self):
        from app.replay import make_replay_server
        cases = (
            ('_messages root', lambda state: state.pop('_messages')),
            ('_observations root', lambda state: state.pop('_observations')),
            ('_messages person', lambda state: state['_messages'].pop('person-1')),
            ('_observations person', lambda state: state['_observations'].pop('person-1')),
        )
        for legacy in (False, True):
            for label, mutate in cases:
                with self.subTest(legacy=legacy, case=label):
                    self._rewrite_fixture_states(mutate, legacy=legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())

    def test_strict_and_legacy_archive_reject_malformed_private_entries_before_startup(self):
        from app.replay import make_replay_server
        for legacy in (False, True):
            for key in ('_messages', '_observations'):
                with self.subTest(legacy=legacy, key=key):
                    self._rewrite_fixture_states(
                        lambda state, key=key: state[key].update({'person-1': [['bad']]}),
                        legacy=legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())

    def test_strict_and_legacy_archive_reject_incomplete_private_entries_before_startup(self):
        from app.replay import make_replay_server
        cases = (
            ('empty message', lambda state: state['_messages'].update({'person-1': [{}]})),
            ('message without text', lambda state: state['_messages'].update({
                'person-1': [{'id': 'message-1', 'time': 0, 'from': 'person-1'}]})),
            ('empty observation', lambda state: state['_observations'].update({'person-1': [{}]})),
            ('observation without source', lambda state: state['_observations'].update({
                'person-1': [{'id': 'observation-1', 'time': 0, 'text': '已知'}]})),
        )
        for legacy in (False, True):
            for label, mutate in cases:
                with self.subTest(legacy=legacy, case=label):
                    self._rewrite_fixture_states(mutate, legacy=legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())

    def test_strict_and_legacy_archive_reject_incomplete_public_place_before_startup(self):
        from app.replay import make_replay_server
        fields = ('name', 'country_id', 'population', 'grain', 'x', 'y', 'neighbors')
        for legacy in (False, True):
            for field in fields:
                with self.subTest(legacy=legacy, field=field):
                    self._rewrite_fixture_states(
                        lambda state, field=field: state['places'][0].pop(field, None),
                        legacy=legacy)
                    with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                        make_replay_server(**self.fixture.kwargs())
            with self.subTest(legacy=legacy, field='person location'):
                self._rewrite_fixture_states(
                    lambda state: state['persons'][0].update(location='missing-place'),
                    legacy=legacy)
                with self.assertRaisesRegex(ValueError, 'INCOMPATIBLE_ARCHIVE'):
                    make_replay_server(**self.fixture.kwargs())

    def test_literal_module_dispatch_help_and_valid_startup_shutdown(self):
        command = [sys.executable, '-B', '-m', 'app.replay',
                   '--source-manifest', str(self.fixture.manifest),
                   '--data-dir', str(self.fixture.data),
                   '--web-root', str(ROOT / 'app/web'),
                   '--nonce', 'issue4-cli', '--port', '0', '--run-for', '0.15']
        env = dict(os.environ, TMPDIR=str(SCRATCH), PYTHONDONTWRITEBYTECODE='1')
        before = hashlib.sha256(self.fixture.db.read_bytes()).hexdigest()
        completed = subprocess.run(command, cwd=ROOT, env=env, capture_output=True,
                                   text=True, timeout=10)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        ready = json.loads(next(line for line in completed.stdout.splitlines() if line.strip()))
        self.assertEqual(ready['event'], 'REPLAY_READY')
        self.assertTrue(ready['ready'])
        self.assertGreater(ready['port'], 0)
        self.assertEqual(hashlib.sha256(self.fixture.db.read_bytes()).hexdigest(), before)
        help_result = subprocess.run([sys.executable, '-B', '-m', 'app.replay', '--help'],
                                     cwd=ROOT, env=env, capture_output=True, text=True,
                                     timeout=10)
        self.assertEqual(help_result.returncode, 0, help_result.stderr)
        for flag in ('--source-manifest', '--data-dir', '--web-root', '--nonce', '--port'):
            self.assertIn(flag, help_result.stdout)


class ForwardCardAndSupervisorContractTests(unittest.TestCase):
    def test_public_card_route_requires_forward_cas_and_rejects_stale_writes(self):
        from app.server import RequestError, make_server

        class World:
            pass

        class Actors:
            adjudicator = None
            real_gateway = None
            real_settings = None

        world = World()
        actors = Actors()

        class Coordinator:
            def __init__(self):
                self.world = world
                self.actors = actors
                self.busy = False
                self.revision = 1
                self.accepted = []

            def edit_card(self, person_id, changes, *, expected_revision=None):
                if expected_revision != self.revision:
                    raise RequestError(409, 'STALE_CARD', '人物卡基准版本已变化')
                self.accepted.append((person_id, changes, expected_revision))
                self.revision += 1
                return {'revision': self.revision, 'person_id': person_id}

            def close(self):
                return None

        coordinator = Coordinator()
        server = make_server(world, actors, port=0, coordinator=coordinator)
        thread = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': 0.01})
        thread.start()

        def request(path, method='GET', body=None, headers=None):
            connection = http.client.HTTPConnection('127.0.0.1', server.server_port, timeout=5)
            try:
                connection.request(method, path, body=body, headers=headers or {})
                response = connection.getresponse()
                raw = response.read()
                value = json.loads(raw) if raw else None
                return response.status, value
            finally:
                connection.close()

        try:
            status, meta = request('/api/meta')
            self.assertEqual(status, 200)
            headers = {
                'Content-Type': 'application/json',
                'Origin': f'http://127.0.0.1:{server.server_port}',
                'X-Theatre-CSRF': meta['csrf'],
            }

            def post(payload):
                raw = json.dumps(payload).encode('utf-8')
                return request('/api/card', 'POST', raw,
                               headers={**headers, 'Content-Length': str(len(raw))})

            base = {'person_id': 'person-1', 'changes': {'mission': '前向修改'}}
            for payload in (base, {**base, 'base_revision': '1'},
                            {**base, 'base_revision': 0}, {**base, 'base_revision': True}):
                status, body = post(payload)
                self.assertEqual(status, 400)
                self.assertEqual(body['error']['code'], 'INVALID_CARD_VERSION')
            status, body = post({**base, 'base_revision': 1})
            self.assertEqual(status, 200)
            self.assertEqual(body['revision'], 2)
            status, body = post({**base, 'base_revision': 1})
            self.assertEqual(status, 409)
            self.assertEqual(body['error']['code'], 'STALE_CARD')
            self.assertEqual(len(coordinator.accepted), 1)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(5)
            self.assertFalse(thread.is_alive())

    def test_card_revision_guard_is_forward_only_and_deterministic(self):
        from app.world import WorldError, WorldStore
        state = {'revision': 1, 'time': 0, 'persons': [{
            'id': 'person-1', 'card': {'values': 'v', 'interests': 'i',
                                      'risk': 'r', 'mission': 'm'},
        }], 'events': []}
        world = WorldStore(SCRATCH / 'issue4-card-contract.sqlite')
        with patch.object(WorldStore, '_mutate',
                          side_effect=lambda operation, **_kwargs: operation(state, None)):
            world.edit_card('person-1', {'mission': '只影响今后的行为'}, expected_revision=1)
        self.assertEqual(state['revision'], 1)
        self.assertEqual(state['persons'][0]['card']['mission'], '只影响今后的行为')
        state['revision'] = 2
        with patch.object(WorldStore, '_mutate',
                          side_effect=lambda operation, **_kwargs: operation(state, None)):
            with self.assertRaises(WorldError) as error:
                world.edit_card('person-1', {'mission': '过期写入'}, expected_revision=1)
        self.assertEqual(error.exception.code, 'STALE_CARD')

    def test_successor_supervisor_is_root_only_and_validates_result_shape(self):
        from app.server import SuccessorSupervisor
        from app.world import WorldError
        calls = []

        class Actors:
            def resolve_lifecycle_jobs(self, root):
                calls.append(root)
                return []

        supervisor = SuccessorSupervisor(object(), Actors())
        self.assertEqual(supervisor.drain('root-entry'), [])
        self.assertEqual(calls, ['root-entry'])

        class BrokenActors:
            def resolve_lifecycle_jobs(self, _root):
                return {}

        with self.assertRaises(WorldError) as error:
            SuccessorSupervisor(object(), BrokenActors()).drain('root-entry')
        self.assertEqual(error.exception.code, 'SUCCESSOR_SUPERVISOR_INVALID')

    def test_source_boundary_labels_real_browser_gate_unverified(self):
        source = (ROOT / 'app/web/app.js').read_text(encoding='utf-8')
        html = (ROOT / 'app/web/index.html').read_text(encoding='utf-8')
        self.assertIn('/api/state', source)
        self.assertIn('/api/person?id=', source)
        self.assertIn('base_revision:snapshot.revision', source)
        self.assertIn('真实浏览器产品验收尚未接入', html)
        self.assertNotIn('innerHTML', source)


if __name__ == '__main__':
    unittest.main()
