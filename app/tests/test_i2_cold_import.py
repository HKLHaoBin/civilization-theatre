"""Focused Issue #2 cold-import and bounded-account contracts."""
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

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
        ledger = _LifecycleLiveLedger()
        limit = 16 * 1024 * 1024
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


if __name__ == '__main__':
    unittest.main()
