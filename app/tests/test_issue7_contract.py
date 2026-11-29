"""Issue #7 pure contract checks; no DB, network, browser, model, or vault.

All provider output and credential values here are synthetic sentinels. These
checks exercise the routing, redaction, and bounded journal seams only; they do
not establish real-service or billing acceptance.
"""
import json
from pathlib import Path
import queue
import tempfile
import threading
from typing import Any, cast
import unittest

from app.actors import ActorHost
from app.credential_adapter import InMemoryCredentialAdapter
from app.provider_adapter import (PiProviderAdapter, ProviderRouter,
                                   RealProviderAdapter)
from app.real_provider import ProviderFault
from app.real_settings import SettingsStore
from app.redaction import exception_code, redact, safe_code


SYNTHETIC_SECRET = 'SYNTHETIC_SECRET_SENTINEL'
REF = 'civilization-theatre/service/' + 'a' * 32


def service_config():
    return {
        'roles': dict(provider='openai-chat-https',
                      base_url='https://service.example.invalid/v1',
                      model='synthetic-role-model', credential_ref=None,
                      timeout_seconds=2, max_retries=1),
        'dm': dict(provider='openai-chat-https',
                   base_url='https://service.example.invalid/v1',
                   model='synthetic-dm-model', credential_ref=None,
                   timeout_seconds=3, max_retries=2),
    }


class _Gateway:
    def __init__(self, *, close_error=None):
        self.role_calls = []
        self.dm_calls = []
        self.closed = 0
        self.close_error = close_error

    def role(self, request, attempt):
        self.role_calls.append((request, attempt))
        return {'route': 'roles'}

    def dm(self, payload, attempt, expected_version):
        self.dm_calls.append((payload, attempt, expected_version))
        return {'route': 'dm'}

    def close(self):
        self.closed += 1
        if self.close_error is not None:
            raise self.close_error


class _FailingAdapter:
    name = 'synthetic-failing-adapter'

    def __init__(self):
        self.closed = 0

    def close(self):
        self.closed += 1
        raise RuntimeError('synthetic adapter close failure')


class _RecordingAdapter:
    def __init__(self, name, events, *, close_error=None):
        self.name = name
        self.events = events
        self.closed = 0
        self.close_error = close_error

    def close(self):
        self.closed += 1
        self.events.append(self.name)
        if self.close_error is not None:
            raise self.close_error


class _AttemptProbe:
    def __init__(self):
        self.cancelled = []

    def cancel(self, error):
        self.cancelled.append(error)


def _bare_close_host(*, router=None, gateway=None, attempt=None):
    host = cast(Any, object.__new__(ActorHost))
    host.provider_router = router
    host.real_gateway = gateway
    host._worker_lock = threading.RLock()
    host._lock = threading.RLock()
    host._process = None
    host._responses = queue.Queue()
    host._readers = []
    host._stop_worker = lambda: None
    host._closing = threading.Event()
    host._closed = False
    host._attempt = attempt
    host._lifecycle_active = None
    host._drain_lease_cleanups = lambda: None
    return host


class ProviderRoutingTests(unittest.TestCase):
    def test_real_routes_are_separate_and_never_fall_back_to_pi(self):
        gateway = _Gateway()
        adapter = RealProviderAdapter(gateway)
        router = ProviderRouter('real', roles=adapter, dm=adapter)
        self.assertEqual(router.snapshot(),
                         {'mode': 'real', 'roles': 'real-gateway', 'dm': 'real-gateway'})
        self.assertEqual(router.role({'private': 'role'}, None), {'route': 'roles'})
        self.assertEqual(router.dm({'private': 'dm'}, None, 'v'), {'route': 'dm'})
        self.assertEqual(len(gateway.role_calls), 1)
        self.assertEqual(len(gateway.dm_calls), 1)
        router.close()
        self.assertEqual(gateway.closed, 1)

        missing_dm = ProviderRouter('real', roles=adapter)
        with self.assertRaisesRegex(ProviderFault, 'REAL_UNCONFIGURED'):
            missing_dm.dm({}, None, None)
        with self.assertRaisesRegex(ValueError, 'REAL_PI_FALLBACK_FORBIDDEN'):
            ProviderRouter('real', roles=adapter, dm=adapter,
                           pi=object())

    def test_scripted_pi_is_a_distinct_explicit_mode(self):
        calls = []
        pi = PiProviderAdapter(
            lambda request, attempt: calls.append((request, attempt)) or {'route': 'pi'})
        router = ProviderRouter('scripted-pi', pi=pi)
        self.assertEqual(router.role({'fake': True}, 'attempt'), {'route': 'pi'})
        self.assertEqual(router.snapshot()['mode'], 'scripted-pi')
        self.assertEqual(len(calls), 1)
        with self.assertRaisesRegex(ProviderFault, 'PI_DM_UNAVAILABLE'):
            router.dm({}, None, None)

    def test_router_close_attempts_all_adapters_in_order_after_failure(self):
        events = []
        roles = _RecordingAdapter('roles', events,
                                  close_error=RuntimeError('synthetic roles close failure'))
        dm = _RecordingAdapter('dm', events)
        router = ProviderRouter('real', roles=roles, dm=dm)

        with self.assertRaisesRegex(RuntimeError, 'synthetic roles close failure'):
            router.close()

        self.assertEqual(events, ['roles', 'dm'])
        self.assertEqual(roles.closed, 1)
        self.assertEqual(dm.closed, 1)


    def test_unconfigured_real_router_fails_before_any_adapter_call(self):
        router = ProviderRouter('real')
        with self.assertRaisesRegex(ProviderFault, 'REAL_UNCONFIGURED'):
            router.role({}, None)
        with self.assertRaisesRegex(ProviderFault, 'REAL_UNCONFIGURED'):
            router.dm({}, None, None)

    def test_bound_real_router_blocks_legacy_pi_start_fallback(self):
        host = cast(Any, object.__new__(ActorHost))
        host.real_gateway = object()
        host.provider_router = None
        host._local = threading.local()
        host._start = lambda: self.fail('real route must not start Pi')
        host.bind_provider_router(ProviderRouter('real'))
        with self.assertRaisesRegex(ProviderFault, 'REAL_UNCONFIGURED'):
            host._request({'synthetic': True})

    def test_bound_scripted_router_handles_dm_without_legacy_provider(self):
        calls = []
        legacy_calls = []
        pi = PiProviderAdapter(
            lambda payload, attempt: calls.append(('role', payload, attempt)) or {'route': 'role'},
            dm_call=lambda payload, attempt, version: calls.append(('dm', payload, attempt, version)) or {'route': 'router'},
        )
        router = ProviderRouter('scripted-pi', pi=pi)

        class AdjudicatorProbe:
            def __init__(self):
                self.provider = None

            def resolve(self, person_id, intent_id, text, provider, **options):
                self.provider = provider
                return provider({'synthetic': True})

        host = cast(Any, object.__new__(ActorHost))
        host.execution_fenced = False
        host._attempt = None
        host._local = threading.local()
        host.adjudicator = adjudicator = AdjudicatorProbe()
        host.dm_provider = lambda payload: legacy_calls.append(payload) or {'route': 'legacy'}
        host.real_gateway = None
        host.provider_router = router

        result = host._submit('person', 'intent', {'action': 'propose', 'text': 'synthetic'})

        self.assertEqual(result, {'route': 'router'})
        self.assertEqual([call[0] for call in calls], ['dm'])
        self.assertEqual(calls[0][3], None)
        self.assertEqual(legacy_calls, [])
        self.assertIsNotNone(adjudicator.provider)

    def test_worker_free_real_gateway_stop_without_router_closes_gateway(self):
        gateway = _Gateway()
        host = cast(Any, object.__new__(ActorHost))
        host.real_gateway = gateway
        host._worker_lock = threading.RLock()
        host._process = None
        host._responses = queue.Queue()
        host._readers = []

        host._stop()

        self.assertEqual(gateway.closed, 1)

    def test_bound_real_router_stop_closes_router_and_gateway(self):
        gateway = _Gateway()
        router = ProviderRouter('real')
        router_closed = []
        original_close = router.close

        def close_router():
            router_closed.append(True)
            original_close()

        router.close = close_router
        host = cast(Any, object.__new__(ActorHost))
        host.real_gateway = gateway
        host.provider_router = None
        host._worker_lock = threading.RLock()
        host._process = None
        host._responses = queue.Queue()
        host._readers = []

        host.bind_provider_router(router)
        host._stop()

        self.assertEqual(router_closed, [True])
        self.assertEqual(gateway.closed, 1)

    def test_bound_real_router_does_not_double_close_adapter_gateway(self):
        gateway = _Gateway()
        adapter = RealProviderAdapter(gateway)
        router = ProviderRouter('real', roles=adapter, dm=adapter)
        host = cast(Any, object.__new__(ActorHost))
        host.real_gateway = gateway
        host.provider_router = router
        host._worker_lock = threading.RLock()
        host._process = None
        host._responses = queue.Queue()
        host._readers = []

        host._stop()

        self.assertEqual(gateway.closed, 1)

    def test_stop_attempts_gateway_and_worker_after_adapter_close_failure(self):
        gateway = _Gateway()
        adapter = _FailingAdapter()
        router = ProviderRouter('real', roles=adapter)
        worker_stops = []
        host = cast(Any, object.__new__(ActorHost))
        host.real_gateway = gateway
        host.provider_router = router
        host._worker_lock = threading.RLock()
        host._stop_worker = lambda: worker_stops.append('worker')

        with self.assertRaisesRegex(RuntimeError, 'synthetic adapter close failure'):
            host._stop()

        self.assertEqual(adapter.closed, 1)
        self.assertEqual(gateway.closed, 1)
        self.assertEqual(worker_stops, ['worker'])

    def test_stop_closes_gateway_when_later_real_adapter_follows_failure(self):
        events = []
        gateway = _Gateway()
        original_gateway_close = gateway.close

        def close_gateway():
            events.append('gateway')
            original_gateway_close()

        gateway.close = close_gateway
        roles = _RecordingAdapter('roles', events,
                                  close_error=RuntimeError('synthetic roles close failure'))
        router = ProviderRouter('real', roles=roles,
                                dm=RealProviderAdapter(gateway))
        host = _bare_close_host(router=router, gateway=gateway)

        with self.assertRaisesRegex(RuntimeError, 'synthetic roles close failure'):
            host._stop()

        self.assertEqual(events, ['roles', 'gateway'])
        self.assertEqual(gateway.closed, 1)

    def test_close_transfers_provider_ownership_and_is_idempotent(self):
        gateway = _Gateway()
        adapter = RealProviderAdapter(gateway)
        router = ProviderRouter('real', roles=adapter, dm=adapter)
        attempt = _AttemptProbe()
        host = _bare_close_host(router=router, gateway=gateway, attempt=attempt)

        host.close()
        host.close()

        self.assertEqual(len(attempt.cancelled), 1)
        self.assertIsNone(host.provider_router)
        self.assertIsNone(host.real_gateway)
        self.assertTrue(host._closed)
        self.assertEqual(gateway.closed, 1)

    def test_close_retry_does_not_reclose_transferred_provider_after_failure(self):
        gateway = _Gateway()
        router = ProviderRouter('real', roles=_FailingAdapter())
        host = _bare_close_host(router=router, gateway=gateway,
                                attempt=_AttemptProbe())

        with self.assertRaisesRegex(RuntimeError, 'synthetic adapter close failure'):
            host.close()
        self.assertFalse(host._closed)
        self.assertIsNone(host.provider_router)
        self.assertIsNone(host.real_gateway)

        host.close()

        self.assertTrue(host._closed)
        self.assertEqual(gateway.closed, 1)

    def test_stop_preserves_original_error_and_records_gateway_cleanup_failure(self):
        gateway = _Gateway(close_error=RuntimeError('synthetic gateway close failure'))
        worker_stops = []
        host = cast(Any, object.__new__(ActorHost))
        host.real_gateway = gateway
        host._worker_lock = threading.RLock()
        host._stop_worker = lambda: worker_stops.append('worker')

        with self.assertRaisesRegex(ValueError, 'synthetic original failure') as caught:
            try:
                raise ValueError('synthetic original failure')
            except ValueError:
                host._stop()
                raise

        self.assertEqual(gateway.closed, 1)
        self.assertEqual(worker_stops, ['worker'])
        self.assertEqual(caught.exception.__notes__,
                         ['Cleanup also failed: RuntimeError'])


class CredentialAndSettingsTests(unittest.TestCase):
    def test_synthetic_credential_is_opaque_and_role_dm_refs_are_independent(self):
        vault = InMemoryCredentialAdapter()
        vault.write(REF, SYNTHETIC_SECRET.encode('utf-8'))
        secret = vault.read(REF)
        self.assertIsNotNone(secret)
        assert secret is not None
        self.assertNotIn(SYNTHETIC_SECRET, repr(secret))
        self.assertEqual(secret.reveal_bytes(), SYNTHETIC_SECRET.encode('utf-8'))
        secret.close()
        with self.assertRaisesRegex(ValueError, 'SECRET_CLOSED'):
            secret.reveal_bytes()

        with tempfile.TemporaryDirectory() as directory:
            store = SettingsStore(Path(directory) / 'services.json',
                                  credential_factory=lambda: vault)
            saved = store.save({'services': service_config(),
                                'secrets': {'roles': SYNTHETIC_SECRET,
                                            'dm': 'SYNTHETIC_DM_KEY'}})
            config = store.snapshot()
            self.assertIsNotNone(config)
            assert config is not None
            self.assertNotEqual(config['roles']['credential_ref'],
                                config['dm']['credential_ref'])
            self.assertIn('"credential_reference_present": true',
                          json.dumps(saved, ensure_ascii=False))
            self.assertNotIn(SYNTHETIC_SECRET,
                             (Path(directory) / 'services.json').read_text())
            self.assertNotIn('SYNTHETIC_DM_KEY',
                             json.dumps(saved, ensure_ascii=False))

    def test_usage_journal_is_idempotent_and_conflicts_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            store = SettingsStore(Path(directory) / 'services.json',
                                  credential_factory=lambda: InMemoryCredentialAdapter())
            event = dict(event='request_started', kind='roles',
                         request_id='b' * 32, request_index=1,
                         input_tokens=None, output_tokens=None, cost=None,
                         billing_status='UNKNOWN')
            first = store.usage(event)
            duplicate = store.usage(dict(event))
            self.assertTrue(first['written'])
            self.assertTrue(duplicate['duplicate'])
            self.assertEqual(len(store.usage_path.read_text().splitlines()), 1)
            conflicting = dict(event, input_tokens=7)
            with self.assertRaisesRegex(ValueError, 'USAGE_EVENT_CONFLICT'):
                store.usage(conflicting)
            self.assertNotIn(SYNTHETIC_SECRET, store.usage_path.read_text())


class RedactionAndPauseContractTests(unittest.TestCase):
    def test_secret_values_and_untrusted_error_codes_are_redacted(self):
        payload = {'secret': SYNTHETIC_SECRET,
                   'nested': [SYNTHETIC_SECRET, {'token': SYNTHETIC_SECRET}],
                   'public': 'SYNTHETIC_PUBLIC'}
        safe = redact(payload, [SYNTHETIC_SECRET])
        serialized = json.dumps(safe, ensure_ascii=False)
        self.assertNotIn(SYNTHETIC_SECRET, serialized)
        self.assertIn('SYNTHETIC_PUBLIC', serialized)
        self.assertEqual(safe_code(SYNTHETIC_SECRET), 'PROVIDER_ERROR')
        class UntrustedFault:
            code = SYNTHETIC_SECRET
        self.assertEqual(exception_code(UntrustedFault()), 'PROVIDER_ERROR')

    def test_set_cookie_keys_are_redacted_case_insensitively(self):
        payload = {
            'Set-Cookie': 'session=SYNTHETIC_COOKIE_SENTINEL',
            'sEt-CoOkIe': 'refresh=SYNTHETIC_COOKIE_SENTINEL',
        }

        safe = cast(dict[str, Any], redact(payload))

        self.assertEqual(safe['Set-Cookie'], '<redacted>')
        self.assertEqual(safe['sEt-CoOkIe'], '<redacted>')

    def test_host_has_fail_closed_pause_boundary(self):
        source = (Path(__file__).resolve().parents[1] / 'actors.py').read_text()
        self.assertIn('pause_on_failure', source)
        self.assertIn('technical_pause(code', source)
        self.assertIn("ACTOR_PROVIDER_MODE_MISMATCH", source)


if __name__ == '__main__':
    unittest.main()
