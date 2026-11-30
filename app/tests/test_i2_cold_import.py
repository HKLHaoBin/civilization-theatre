"""Focused Issue #2 cold-import and bounded-account contracts."""
from contextlib import closing, contextmanager
import copy
import hashlib
import json
from pathlib import Path
import sqlite3
import shutil
import tempfile
import unittest
from unittest.mock import patch

from app.adjudication import Adjudicator
from app.coordinator_scheduler import _LifecycleLiveLedger, _LifecycleLiveLimit
from app.scenario import ScenarioError, canonical_source_bytes, load_scenario, source_digest, validate_scenario
from app.world import WorldError, WorldStore

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = 'C:/Users/We3q/AppData/Local/hermes/cache/scratch'


class I2ColdImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.geo = json.loads((ROOT / 'data/geography.json').read_text(encoding='utf-8'))
        self.pack = json.loads((ROOT / 'data/scenarios/iron-4.json').read_text(encoding='utf-8'))

    def test_canonical_source_digest_accepts_checkout_line_endings_only(self):
        lf = b'{"value":"line\n"}\n'
        crlf = lf.replace(b'\n', b'\r\n')
        self.assertEqual(canonical_source_bytes(lf), lf)
        self.assertEqual(canonical_source_bytes(crlf), lf)
        self.assertEqual(source_digest(lf), source_digest(crlf))
        with self.assertRaises(UnicodeError):
            canonical_source_bytes(b'{"value":"line\rvalue"}')

    def test_cross_namespace_place_identity_and_duplicate_loader_keys_are_rejected(self):
        invalid = json.loads(json.dumps(self.pack))
        invalid['countries'][0]['places'][0]['id'] = invalid['countries'][0]['id']
        with self.assertRaises(ScenarioError) as error:
            validate_scenario(invalid, self.geo)
        self.assertEqual(error.exception.code, 'INVALID_SCENARIO')
        duplicate = self.base / 'duplicate.json'
        duplicate.write_text('{"version":"a","version":"b"}', encoding='utf-8')
        with self.assertRaises(ScenarioError) as error:
            load_scenario(duplicate)
        self.assertEqual(error.exception.code, 'INVALID_SCENARIO')

    def test_duplicate_restore_snapshot_is_refused_without_world_creation(self):
        path = self.base / 'duplicate-restore.sqlite'
        db = sqlite3.connect(path)
        try:
            db.executescript(
                'CREATE TABLE snapshots(seq INTEGER PRIMARY KEY,state TEXT NOT NULL);'
                'CREATE TABLE intents(id TEXT PRIMARY KEY,person TEXT NOT NULL,payload TEXT NOT NULL,receipt TEXT);'
            )
            db.execute('INSERT INTO snapshots VALUES(1,?)', ('{"world_id":"a","world_id":"b"}',))
            db.commit()
        finally:
            db.close()
        with self.assertRaises(WorldError) as error:
            WorldStore(path).initialize()
        self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')

    def test_empty_snapshots_table_is_invalid_at_live_and_cold_boundaries(self):
        for with_intents in (False, True):
            for boundary in ('live', 'cold'):
                with self.subTest(with_intents=with_intents, boundary=boundary):
                    path = self.base / f'empty-snapshots-{with_intents}-{boundary}.sqlite'
                    with closing(sqlite3.connect(path)) as db:
                        db.execute('CREATE TABLE snapshots(seq INTEGER PRIMARY KEY,state TEXT NOT NULL)')
                        if with_intents:
                            db.execute('CREATE TABLE intents(id TEXT PRIMARY KEY,person TEXT NOT NULL,payload TEXT NOT NULL,receipt TEXT)')
                        db.commit()
                    before = path.read_bytes()
                    world = WorldStore(path)
                    with self.assertRaises(WorldError) as error:
                        if boundary == 'live':
                            world._mutate(lambda state, db: None)
                        else:
                            world.initialize()
                    self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')
                    self.assertNotIsInstance(error.exception, (TypeError, sqlite3.OperationalError))
                    self.assertEqual(path.read_bytes(), before)

    def test_empty_snapshots_created_before_cold_writer_are_invalid(self):
        from app import world as world_module
        original_writer = world_module._lc_cold1136_writer

        @contextmanager
        def created_before_writer(world, entry):
            with original_writer(world, entry) as db:
                db.execute('CREATE TABLE snapshots(seq INTEGER PRIMARY KEY,state TEXT NOT NULL)')
                db.execute('CREATE TABLE intents(id TEXT PRIMARY KEY,person TEXT NOT NULL,payload TEXT NOT NULL,receipt TEXT)')
                yield db

        path = self.base / 'concurrent-empty-snapshots.sqlite'
        with patch('app.world._lc_cold1136_writer', created_before_writer):
            with self.assertRaises(WorldError) as error:
                WorldStore(path).initialize()
        self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM snapshots').fetchone()[0], 0)

    def test_mutation_rollback_leaves_durable_state_untouched(self):
        path = self.base / 'rollback.sqlite'
        world = WorldStore(path)
        initial = world.initialize()
        before = path.read_bytes()

        def explode(state, db):
            state['time'] = 123
            raise RuntimeError('i2 rollback probe')

        with self.assertRaisesRegex(RuntimeError, 'i2 rollback probe'):
            world._mutate(explode)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(world.snapshot(), initial)

    def test_live_account_poison_refuses_sibling_and_renewal(self):
        limit = 16 * 1024 * 1024
        # I2's poison/refusal regression uses the former bounded fixture cap;
        # I5 raises the production cap while keeping this ledger contract.
        with patch.object(_LifecycleLiveLedger, 'LIMIT', limit):
            ledger = _LifecycleLiveLedger()
            lease = ledger.hold(limit - 1024, 'i2-under-cap')
            self.assertEqual(lease.charge, limit - 512)
            with self.assertRaises(_LifecycleLiveLimit):
                ledger.hold(2048, 'i2-over-cap')
            self.assertTrue(ledger.failed)
            for role in ('i2-sibling', 'i2-renewal'):
                with self.assertRaises(_LifecycleLiveLimit):
                    ledger.hold(1, role)

    def test_four_country_cold_open_readback_and_world_identity(self):
        scenario_path = self.base / 'iron-4.json'
        scenario_path.write_text(json.dumps(self.pack, ensure_ascii=False), encoding='utf-8')
        world = WorldStore(self.base / 'iron-4.sqlite', scenario_path)
        first = world.initialize()
        self.assertIsNotNone(first)
        reopened = WorldStore(self.base / 'iron-4.sqlite', scenario_path).initialize()
        self.assertEqual(first, reopened)
        self.assertEqual((first['revision'], first['time'], len(first['countries'])), (1, 0, 4))
        self.assertEqual(world.snapshot(1), first)
        expected = json.dumps(self.pack, ensure_ascii=False, sort_keys=True,
                              separators=(',', ':'), allow_nan=False).encode('utf-8')
        self.assertEqual(first['scenario_sha256'], hashlib.sha256(expected).hexdigest())

    def test_mutation_post_guard_uses_immutable_genesis_for_all_frozen_rule_families(self):
        cases = (
            ('pathology', ROOT / 'data/scenarios/iron-4.json',
             lambda state: state['pathology'].__setitem__('open_contacts', 21),
             'FROZEN_PATHOLOGY'),
            ('economy', ROOT / 'data/scenarios/staged-projects-v1-iron-4.json',
             lambda state: state['_config']['economy']['units'].__setitem__('iron', 'tampered'),
             'FROZEN_ECONOMY'),
            ('p04', ROOT / 'data/scenarios/event-wakeup-v1-iron-4.json',
             lambda state: state['_config']['event_wakeup'].__setitem__('temporary_steps', 2),
             'FROZEN_EVENT_WAKEUP'),
            ('military', ROOT / 'data/scenarios/military-v1-iron-4.json',
             lambda state: state['_config']['military'].__setitem__('grain_per_soldier_day', 2),
             'FROZEN_MILITARY'),
        )
        for label, scenario_path, tamper, code in cases:
            with self.subTest(rule=label):
                db_path = self.base / f'frozen-{label}.sqlite'
                world = WorldStore(db_path, scenario_path=scenario_path)
                world.initialize()
                before = db_path.read_bytes()
                with self.assertRaises(WorldError) as error:
                    world._mutate(lambda state, db, tamper=tamper: tamper(state))
                self.assertEqual(error.exception.code, code)
                self.assertEqual(db_path.read_bytes(), before)

    def test_legacy_embedded_geography_mutation_uses_first_snapshot_baseline(self):
        path = self.base / 'legacy-embedded-geography.sqlite'
        scenario_path = ROOT / 'data/scenarios/iron-4.json'
        WorldStore(path, scenario_path=scenario_path).initialize()
        with closing(sqlite3.connect(path)) as db:
            state = json.loads(db.execute('SELECT state FROM snapshots WHERE seq=1').fetchone()[0])
            # A small embedded legacy graph isolates the frozen-baseline
            # contract from the separate 16 MiB geography loan contract.
            state['_geography'] = {}
            db.execute('DROP TRIGGER snapshots_no_update')
            db.execute('UPDATE snapshots SET state=? WHERE seq=1',
                       (json.dumps(state, ensure_ascii=False, separators=(',', ':'), allow_nan=False),))
            db.commit()
        world = WorldStore(path, scenario_path=scenario_path)
        with self.assertRaises(WorldError) as error:
            world._mutate(lambda current, db: current['pathology'].__setitem__('open_contacts', 21))
        self.assertEqual(error.exception.code, 'FROZEN_PATHOLOGY')

    def test_legacy_p071_without_pathology_digest_cold_restores_false_marker(self):
        scenario_path = ROOT / 'data/scenarios/iron-4.json'
        source = self.base / 'p071-source.sqlite'
        WorldStore(source, scenario_path=scenario_path).initialize()
        with closing(sqlite3.connect(source)) as db:
            state = json.loads(db.execute('SELECT state FROM snapshots WHERE seq=1').fetchone()[0])
            state['_geography'] = json.loads(
                db.execute("SELECT value FROM world_constants WHERE key='geography'").fetchone()[0])
        state.pop('pathology_sha256')
        state['pathology_frozen_at'] = False
        raw = json.dumps(state, ensure_ascii=False, sort_keys=True,
                         separators=(',', ':'), allow_nan=False)
        path = self.base / 'p071-legacy.sqlite'
        with closing(sqlite3.connect(path)) as db:
            db.executescript(
                'CREATE TABLE snapshots(seq INTEGER PRIMARY KEY,state TEXT NOT NULL);'
                'CREATE TABLE intents(id TEXT PRIMARY KEY,person TEXT NOT NULL,payload TEXT NOT NULL,receipt TEXT);'
            )
            db.execute('INSERT INTO snapshots VALUES(1,?)', (raw,))
            db.commit()
        restored = WorldStore(path).initialize()
        self.assertFalse(restored['pathology_frozen_at'])
        self.assertNotIn('pathology_sha256', restored)
        self.assertEqual(WorldStore(path).snapshot(1), restored)

    def test_pathology_tampering_against_first_snapshot_keeps_stable_domain_errors(self):
        scenario_path = ROOT / 'data/scenarios/iron-4.json'
        cases = (
            ('legacy-false-marker', lambda state: state.__setitem__('pathology_frozen_at', False),
             'FROZEN_PATHOLOGY'),
            ('modern-missing-digest', lambda state: state.pop('pathology_sha256'),
             'INVALID_SNAPSHOT'),
            ('modern-wrong-digest', lambda state: state.__setitem__('pathology_sha256', '0' * 64),
             'FROZEN_PATHOLOGY'),
        )
        for label, tamper, expected in cases:
            with self.subTest(tamper=label):
                path = self.base / f'pathology-order-{label}.sqlite'
                world = WorldStore(path, scenario_path=scenario_path)
                world.initialize()
                world.control('resume')
                with closing(sqlite3.connect(path)) as db:
                    state = json.loads(db.execute(
                        'SELECT state FROM snapshots ORDER BY seq DESC LIMIT 1').fetchone()[0])
                    state['revision'] += 1
                    tamper(state)
                    db.execute('INSERT INTO snapshots VALUES (?,?)',
                               (state['revision'], json.dumps(state, ensure_ascii=False,
                                                               sort_keys=True, separators=(',', ':'),
                                                               allow_nan=False)))
                    db.commit()
                    before = db.execute('SELECT seq,state FROM snapshots ORDER BY seq').fetchall()
                with self.assertRaises(WorldError) as error:
                    world._mutate(lambda current, db: None)
                self.assertEqual(error.exception.code, expected)
                with closing(sqlite3.connect(path)) as db:
                    self.assertEqual(db.execute('SELECT seq,state FROM snapshots ORDER BY seq').fetchall(), before)

    def test_modern_snapshot_without_pathology_digest_is_invalid_snapshot(self):
        scenario_path = ROOT / 'data/scenarios/iron-4.json'
        source = self.base / 'modern-digest-source.sqlite'
        WorldStore(source, scenario_path=scenario_path).initialize()
        for index, marker in enumerate((0, 1, True, None, 0.0, '0', -1)):
            with self.subTest(marker=marker):
                path = self.base / f'modern-missing-digest-{index}.sqlite'
                shutil.copyfile(source, path)
                with closing(sqlite3.connect(path)) as db:
                    state = json.loads(db.execute(
                        'SELECT state FROM snapshots WHERE seq=1').fetchone()[0])
                    state.pop('pathology_sha256')
                    state['pathology_frozen_at'] = marker
                    db.execute('DROP TRIGGER snapshots_no_update')
                    db.execute('UPDATE snapshots SET state=? WHERE seq=1', (
                        json.dumps(state, ensure_ascii=False, sort_keys=True,
                                   separators=(',', ':')),))
                    db.execute("CREATE TRIGGER snapshots_no_update BEFORE UPDATE ON snapshots BEGIN SELECT RAISE(ABORT, 'immutable snapshots'); END")
                    db.commit()
                with self.assertRaises(WorldError) as error:
                    WorldStore(path, scenario_path=scenario_path).initialize()
                self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')
                self.assertNotIsInstance(error.exception, sqlite3.OperationalError)

    def test_legacy_trailing_comma_before_final_geography_is_invalid_for_cold_and_live(self):
        scenario_path = ROOT / 'data/scenarios/iron-4.json'
        source = self.base / 'legacy-trailing-source.sqlite'
        WorldStore(source, scenario_path=scenario_path).initialize()
        with closing(sqlite3.connect(source)) as db:
            state = json.loads(db.execute('SELECT state FROM snapshots WHERE seq=1').fetchone()[0])
        state['_geography'] = {}
        valid = json.dumps(state, ensure_ascii=False, separators=(',', ':'))
        malformed = valid[:-1] + ',}'

        for label in ('cold', 'live'):
            with self.subTest(path=label):
                path = self.base / f'legacy-trailing-{label}.sqlite'
                with closing(sqlite3.connect(path)) as db:
                    db.executescript(
                        'CREATE TABLE snapshots(seq INTEGER PRIMARY KEY,state TEXT NOT NULL);'
                        'CREATE TABLE intents(id TEXT PRIMARY KEY,person TEXT NOT NULL,payload TEXT NOT NULL,receipt TEXT);'
                    )
                    db.execute('INSERT INTO snapshots VALUES(1,?)', (malformed,))
                    db.commit()
                world = WorldStore(path, scenario_path=scenario_path)
                with self.assertRaises(WorldError) as error:
                    if label == 'cold':
                        world.initialize()
                    else:
                        world._mutate(lambda current, db: None)
                self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')
                self.assertNotIsInstance(error.exception, json.JSONDecodeError)

    def test_malformed_utf8_snapshot_text_is_invalid_for_cold_and_live_restore(self):
        scenario_path = ROOT / 'data/scenarios/iron-4.json'
        source = self.base / 'malformed-utf8-source.sqlite'
        WorldStore(source, scenario_path=scenario_path).initialize()

        for label in ('cold', 'live'):
            with self.subTest(path=label):
                path = self.base / f'malformed-utf8-{label}.sqlite'
                shutil.copyfile(source, path)
                with closing(sqlite3.connect(path)) as db:
                    db.execute('DROP TRIGGER snapshots_no_update')
                    db.execute('UPDATE snapshots SET state=CAST(? AS TEXT) WHERE seq=1',
                               (sqlite3.Binary(b'\xff{'),))
                    db.execute("CREATE TRIGGER snapshots_no_update BEFORE UPDATE ON snapshots BEGIN SELECT RAISE(ABORT, 'immutable snapshots'); END")
                    db.commit()
                world = WorldStore(path, scenario_path=scenario_path)
                with self.assertRaises(WorldError) as error:
                    if label == 'cold':
                        world.initialize()
                    else:
                        world._mutate(lambda current, db: None)
                self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')
                self.assertNotIsInstance(error.exception, sqlite3.OperationalError)

    def test_malformed_utf8_persisted_geography_fields_are_invalid_for_cold_and_live_restore(self):
        scenario_path = ROOT / 'data/scenarios/military-v1-iron-4.json'
        source = self.base / 'malformed-geography-source.sqlite'
        WorldStore(source, scenario_path=scenario_path).initialize()

        cases = (('value', b'\xff{'), ('sha256', b'\xffbusy'))
        for field, raw in cases:
            for label in ('cold', 'live'):
                with self.subTest(field=field, path=label):
                    path = self.base / f'malformed-geography-{field}-{label}.sqlite'
                    shutil.copyfile(source, path)
                    with closing(sqlite3.connect(path)) as db:
                        db.execute('DROP TRIGGER constants_no_update')
                        db.execute(
                            f"UPDATE world_constants SET {field}=CAST(? AS TEXT) WHERE key='geography'",
                            (sqlite3.Binary(raw),),
                        )
                        db.execute("CREATE TRIGGER constants_no_update BEFORE UPDATE ON world_constants BEGIN SELECT RAISE(ABORT, 'immutable world constants'); END")
                        db.commit()
                    world = WorldStore(path, scenario_path=scenario_path)
                    with self.assertRaises(WorldError) as error:
                        if label == 'cold':
                            world.initialize()
                        else:
                            world._mutate(lambda current, db: None)
                    self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')
                    self.assertNotIsInstance(error.exception, sqlite3.OperationalError)

    def test_adjudicator_preview_direct_restore_classifies_malformed_geography_fetch(self):
        scenario_path = ROOT / 'data/scenarios/military-v1-iron-4.json'
        cases = (('value', b'\xff{'), ('sha256', b'\xffbusy'))
        for field, raw in cases:
            with self.subTest(field=field):
                path = self.base / f'adjudicator-preview-malformed-{field}.sqlite'
                world = WorldStore(path, scenario_path=scenario_path)
                world.initialize()
                world.control('resume')
                adjudicator = Adjudicator(world)
                initial = world.snapshot()
                assert initial is not None
                person_id = initial['persons'][0]['id']
                intent_id = f'direct-preview-{field}'
                adjudicator.propose(person_id, intent_id, 'direct restore')
                state = world.snapshot()
                assert state is not None
                version = adjudicator.record(person_id, intent_id, {
                    'world_id': state['world_id'], 'base_revision': state['revision'],
                    'ruling': '成功', 'reason': 'direct restore', 'goal': 'wait',
                    'costs': [], 'benefits': [], 'effects': [{'action': 'wait'}],
                })
                with closing(sqlite3.connect(path)) as db:
                    db.execute('DROP TRIGGER constants_no_update')
                    db.execute(
                        f"UPDATE world_constants SET {field}=CAST(? AS TEXT) WHERE key='geography'",
                        (sqlite3.Binary(raw),),
                    )
                    db.execute("CREATE TRIGGER constants_no_update BEFORE UPDATE ON world_constants BEGIN SELECT RAISE(ABORT, 'immutable world constants'); END")
                    db.commit()
                with self.assertRaises(WorldError) as error:
                    adjudicator.preview(person_id, intent_id, version)
                self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')
                self.assertNotIsInstance(error.exception, sqlite3.OperationalError)

    def test_malformed_snapshot_busy_text_is_invalid_without_storage_retry(self):
        scenario_path = ROOT / 'data/scenarios/iron-4.json'
        source = self.base / 'busy-text-source.sqlite'
        WorldStore(source, scenario_path=scenario_path).initialize()

        for label in ('cold', 'live'):
            with self.subTest(path=label):
                path = self.base / f'busy-text-{label}.sqlite'
                shutil.copyfile(source, path)
                with closing(sqlite3.connect(path)) as db:
                    db.execute('DROP TRIGGER snapshots_no_update')
                    db.execute(
                        'UPDATE snapshots SET state=CAST(? AS TEXT) WHERE seq=1',
                        (sqlite3.Binary(b'\xffbusy'),),
                    )
                    db.execute("CREATE TRIGGER snapshots_no_update BEFORE UPDATE ON snapshots BEGIN SELECT RAISE(ABORT, 'immutable snapshots'); END")
                    db.commit()
                world = WorldStore(path, scenario_path=scenario_path)
                with self.assertRaises(WorldError) as error:
                    if label == 'cold':
                        world.initialize()
                    else:
                        world._mutate(lambda current, db: None)
                self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')
                self.assertNotIsInstance(error.exception, sqlite3.OperationalError)

    def test_structurally_invalid_json_roots_are_invalid_snapshot_before_scenario_checks(self):
        scenario_path = ROOT / 'data/scenarios/iron-4.json'
        roots = ('{}', '[]', 'null', '"not-a-world"', '0', 'true', '{"_config":{}}')
        for label, raw in enumerate(roots):
            for operation in ('cold', 'live'):
                with self.subTest(root=raw, operation=operation):
                    path = self.base / f'invalid-root-{label}-{operation}.sqlite'
                    with closing(sqlite3.connect(path)) as db:
                        db.executescript(
                            'CREATE TABLE snapshots(seq INTEGER PRIMARY KEY,state TEXT NOT NULL);'
                            'CREATE TABLE intents(id TEXT PRIMARY KEY,person TEXT NOT NULL,payload TEXT NOT NULL,receipt TEXT);'
                        )
                        db.execute('INSERT INTO snapshots VALUES(1,?)', (raw,))
                        db.commit()
                    world = WorldStore(path, scenario_path=scenario_path)
                    with self.assertRaises(WorldError) as error:
                        if operation == 'cold':
                            world.initialize()
                        else:
                            world._mutate(lambda current, db: None)
                    self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')

    def test_pending_high_surrogate_followed_by_text_is_invalid_snapshot(self):
        from app.coordinator_scheduler import _LifecycleJSONScan

        scanner = _LifecycleJSONScan(r'"\ud800x\udc00"', _LifecycleLiveLedger())
        with self.assertRaises(UnicodeError):
            scanner.value()

        scenario_path = ROOT / 'data/scenarios/iron-4.json'
        source = self.base / 'legacy-surrogate-source.sqlite'
        WorldStore(source, scenario_path=scenario_path).initialize()
        with closing(sqlite3.connect(source)) as db:
            state = json.loads(db.execute('SELECT state FROM snapshots WHERE seq=1').fetchone()[0])
        state['_geography'] = {'invalid': '\ud800x'}
        raw = json.dumps(state, ensure_ascii=True, separators=(',', ':'))
        path = self.base / 'legacy-surrogate.sqlite'
        with closing(sqlite3.connect(path)) as db:
            db.executescript(
                'CREATE TABLE snapshots(seq INTEGER PRIMARY KEY,state TEXT NOT NULL);'
                'CREATE TABLE intents(id TEXT PRIMARY KEY,person TEXT NOT NULL,payload TEXT NOT NULL,receipt TEXT);'
            )
            db.execute('INSERT INTO snapshots VALUES(1,?)', (raw,))
            db.commit()
        with self.assertRaises(WorldError) as error:
            WorldStore(path, scenario_path=scenario_path)._mutate(lambda current, db: None)
        self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')

    def test_cold_validator_recursion_is_invalid_snapshot(self):
        path = self.base / 'validator-recursion.sqlite'
        WorldStore(path).initialize()
        with patch.object(WorldStore, '_lifecycle_check', side_effect=RecursionError):
            with self.assertRaises(WorldError) as error:
                WorldStore(path).initialize()
        self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')

    def test_split_top_field_precharges_many_member_projection_before_ledger_bypass(self):
        from app import coordinator_scheduler as scheduler
        from app import world as world_module
        raw = '{"_geography":{}' + ''.join(f',"member-{i}":0' for i in range(60000)) + '}'
        self.assertLess(len(raw.encode('utf-8')), 1024 * 1024)
        owner = None
        with patch.object(_LifecycleLiveLedger, 'LIMIT', 16 * 1024 * 1024):
            with self.assertRaises(_LifecycleLiveLimit):
                with scheduler._lifecycle_operation_scope() as owner:
                    world_module._lc_split_top_field(raw, '_geography')
        assert owner is not None
        self.assertTrue(owner.failed)
        self.assertTrue(owner.memory.failed)
        debt = owner.memory.live
        with self.assertRaises(_LifecycleLiveLimit):
            owner.memory.hold(1, 'i2-split-after-poison')
        self.assertEqual(owner.memory.live, debt)

    def test_split_top_field_near_cap_retains_returned_material_until_poison(self):
        from app import coordinator_scheduler as scheduler
        from app import world as world_module

        class Entry:
            def check(self):
                return None

        raw = json.dumps(
            {'_geography': {'payload': 'x' * 980000}, 'revision': 1},
            separators=(',', ':'))
        encoded_size = len(raw.encode('utf-8'))
        self.assertGreater(encoded_size, 900 * 1024)
        self.assertLess(encoded_size, 1024 * 1024)
        owner = None
        with patch.object(_LifecycleLiveLedger, 'LIMIT', 16 * 1024 * 1024):
            with self.assertRaises(_LifecycleLiveLimit):
                with scheduler._lifecycle_operation_scope() as owner:
                    split = world_module._lc_split_top_field(raw, '_geography')
                    self.assertIsNotNone(split)
                    # The projection, field string, parsed keys/tuples and their
                    # carrier must still occupy the live ledger before decoding.
                    self.assertGreater(owner.memory.live, encoded_size)
                    world_module._lc_cold1136_json(split[0], owner, Entry())
                    world_module._lc_cold1136_json(split[1], owner, Entry())
        assert owner is not None
        self.assertTrue(owner.failed)
        self.assertTrue(owner.memory.failed)
        debt = owner.memory.live
        with self.assertRaises(_LifecycleLiveLimit):
            owner.memory.hold(1, 'i2-near-cap-after-poison')
        self.assertEqual(owner.memory.live, debt)

    def test_source_validation_is_strict_before_digest_and_lone_cr_is_source_drift(self):
        duplicate = '{"regions":' + json.dumps(self.geo['regions'], ensure_ascii=False,
                                                  separators=(',', ':')) + ',' + json.dumps(
                                                      self.geo, ensure_ascii=False,
                                                      separators=(',', ':'))[1:]
        nonfinite_geo = copy.deepcopy(self.geo)
        nonfinite_geo['regions'][0]['neighbors'][0]['source_length'] = float('nan')
        nonfinite = json.dumps(nonfinite_geo, ensure_ascii=False, separators=(',', ':'), allow_nan=True)
        surrogate_geo = copy.deepcopy(self.geo)
        surrogate_geo['regions'][0]['i2_surrogate'] = '\ud800'
        surrogate = json.dumps(surrogate_geo, ensure_ascii=True, separators=(',', ':'), allow_nan=False)
        lone_cr = (ROOT / 'data/geography.json').read_bytes() + b'\r'
        cases = (
            ('duplicate', duplicate.encode('utf-8')),
            ('nonfinite', nonfinite.encode('utf-8')),
            ('surrogate', surrogate.encode('utf-8')),
            ('malformed', b'{"regions":'),
            ('lone-cr', lone_cr),
        )
        for label, raw in cases:
            with self.subTest(source=label):
                data = self.base / f'source-{label}'
                data.mkdir()
                (data / 'geography.json').write_bytes(raw)
                config = copy.deepcopy(self.pack)
                config['geography_sha256'] = '0' * 64
                scenario = self.base / f'source-{label}.json'
                scenario.write_text(json.dumps(config, ensure_ascii=False), encoding='utf-8')
                world = WorldStore(self.base / f'source-{label}.sqlite', scenario_path=scenario)
                with patch('app.world.DATA', data), self.assertRaises(WorldError) as error:
                    world.initialize()
                self.assertEqual(error.exception.code, 'SOURCE_DRIFT')

    def test_restore_rejects_self_consistent_duplicate_nonfinite_and_surrogate_geography(self):
        scenario_path = ROOT / 'data/scenarios/military-v1-iron-4.json'
        source = self.base / 'military-source.sqlite'
        WorldStore(source, scenario_path=scenario_path).initialize()
        with closing(sqlite3.connect(source)) as db:
            original = db.execute("SELECT value FROM world_constants WHERE key='geography'").fetchone()[0]
        regions = json.loads(original)
        canonical_regions = json.dumps(regions, ensure_ascii=False, separators=(',', ':'))
        duplicate = ('{"place-0":' + json.dumps(regions['place-0'], ensure_ascii=False,
                                                   separators=(',', ':')) + ',' + canonical_regions[1:])
        nonfinite_regions = copy.deepcopy(regions)
        nonfinite_regions['place-0']['neighbors'][0]['source_length'] = float('nan')
        nonfinite = json.dumps(nonfinite_regions, ensure_ascii=False, separators=(',', ':'), allow_nan=True)
        surrogate_regions = copy.deepcopy(regions)
        surrogate_regions['place-0']['i2_surrogate'] = '\ud800'
        surrogate = json.dumps(surrogate_regions, ensure_ascii=True, separators=(',', ':'), allow_nan=False)
        malformed = '{broken'
        for label, raw in (('duplicate', duplicate), ('nonfinite', nonfinite),
                           ('surrogate', surrogate), ('malformed', malformed)):
            with self.subTest(geography=label):
                target = self.base / f'military-{label}.sqlite'
                shutil.copyfile(source, target)
                with closing(sqlite3.connect(target)) as db:
                    db.execute('DROP TRIGGER constants_no_update')
                    db.execute('UPDATE world_constants SET value=?,sha256=? WHERE key=?',
                               (raw, hashlib.sha256(raw.encode('utf-8')).hexdigest(), 'geography'))
                    db.commit()
                with self.assertRaises(WorldError) as error:
                    WorldStore(target, scenario_path=scenario_path).initialize()
                self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')

    def test_cold_json_recursion_is_invalid_snapshot(self):
        path = self.base / 'recursive.sqlite'
        raw = '[' * 1200 + '0' + ']' * 1200
        with closing(sqlite3.connect(path)) as db:
            db.executescript(
                'CREATE TABLE snapshots(seq INTEGER PRIMARY KEY,state TEXT NOT NULL);'
                'CREATE TABLE intents(id TEXT PRIMARY KEY,person TEXT NOT NULL,payload TEXT NOT NULL,receipt TEXT);'
            )
            db.execute('INSERT INTO snapshots VALUES(1,?)', (raw,))
            db.commit()
        with self.assertRaises(WorldError) as error:
            WorldStore(path).initialize()
        self.assertEqual(error.exception.code, 'INVALID_SNAPSHOT')


if __name__ == '__main__':
    unittest.main()
