"""Issue #7 pure contract checks; no DB, network, browser, model, or vault.

All provider output and credential values here are synthetic sentinels. These
checks exercise the routing, redaction, and bounded journal seams only; they do
not establish real-service or billing acceptance.
"""
from contextlib import contextmanager
import json
from pathlib import Path
import queue
import tempfile
import threading
from types import SimpleNamespace
from typing import Any, cast
import unittest
from unittest.mock import patch

from app import coordinator_scheduler as scheduler
from app.actors import ActorHost
from app.actor_execution import (ActorRunError, Attempt, ExecutionPolicy,
                                 LifecycleCallBudget, PreparationBudget)
from app.coordinator_execution import CoordinatorAttempt, CoordinatorPermit
from app.credential_adapter import InMemoryCredentialAdapter
from app.provider_adapter import (PiProviderAdapter, ProviderRouter,
                                   RealProviderAdapter)
from app.real_provider import ProviderFault
from app.real_settings import SettingsStore
from app.redaction import exception_code, redact, safe_code
from app.server import Coordinator
from app.usage_accounting import UsageJournal, UsageJournalError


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


class _NonIdempotentGateway(_Gateway):
    def close(self):
        if self.closed:
            raise AssertionError('synthetic transport closed twice')
        super().close()


class _FailingAdapter:
    name = 'synthetic-failing-adapter'

    def __init__(self):
        self.closed = 0

    def close(self):
        self.closed += 1
        raise RuntimeError('synthetic adapter close failure')


class _RetryAdapter:
    name = 'synthetic-retry-adapter'

    def __init__(self, failures=1):
        self.failures = failures
        self.closed = 0

    def close(self):
        self.closed += 1
        if self.failures:
            self.failures -= 1
            raise RuntimeError('synthetic retryable adapter close failure')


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


class _BlockingAdapter:
    name = 'synthetic-blocking-adapter'

    def __init__(self):
        self.entered = threading.Event()
        self.release = threading.Event()
        self.close_seen = threading.Event()
        self.calls = 0

    def role(self, request, attempt):
        self.calls += 1
        self.entered.set()
        self.release.wait(3)
        return {'route': 'blocked'}

    def close(self):
        self.close_seen.set()


class _BoundaryAdapter:
    name = 'synthetic-boundary-adapter'

    def __init__(self):
        self.role_lookup = threading.Event()
        self.dm_lookup = threading.Event()
        self.release_lookup = threading.Event()
        self.close_seen = threading.Event()
        self.closed = 0
        self.calls = []

    def _role(self, request, attempt):
        self.calls.append(('role', request, attempt))
        return {'route': 'boundary-role'}

    def _dm(self, payload, attempt, expected_version):
        self.calls.append(('dm', payload, attempt, expected_version))
        return {'route': 'boundary-dm'}

    @property
    def role(self):
        self.role_lookup.set()
        if not self.release_lookup.wait(3):
            raise AssertionError('synthetic role lookup gate timed out')
        return self._role

    @property
    def dm(self):
        self.dm_lookup.set()
        if not self.release_lookup.wait(3):
            raise AssertionError('synthetic dm lookup gate timed out')
        return self._dm

    def close(self):
        self.closed += 1
        self.close_seen.set()


class _BoundaryGateway:
    def __init__(self):
        self.role_lookup = threading.Event()
        self.dm_lookup = threading.Event()
        self.release_lookup = threading.Event()
        self.close_seen = threading.Event()
        self.closed = 0
        self.role_calls = []
        self.dm_calls = []

    def _role(self, request, attempt):
        self.role_calls.append((request, attempt))
        return {'route': 'boundary-role'}

    def _dm(self, payload, attempt, expected_version):
        self.dm_calls.append((payload, attempt, expected_version))
        return {'route': 'boundary-dm'}

    @property
    def role(self):
        self.role_lookup.set()
        if not self.release_lookup.wait(3):
            raise AssertionError('synthetic gateway role lookup gate timed out')
        return self._role

    @property
    def dm(self):
        self.dm_lookup.set()
        if not self.release_lookup.wait(3):
            raise AssertionError('synthetic gateway dm lookup gate timed out')
        return self._dm

    def close(self):
        self.closed += 1
        self.close_seen.set()


class _BlockingGateway(_Gateway):
    def __init__(self):
        super().__init__()
        self.entered = threading.Event()
        self.release = threading.Event()

    def role(self, request, attempt):
        self.entered.set()
        if not self.release.wait(3):
            raise AssertionError('synthetic gateway call gate timed out')
        return super().role(request, attempt)

    def dm(self, payload, attempt, expected_version):
        self.entered.set()
        if not self.release.wait(3):
            raise AssertionError('synthetic gateway call gate timed out')
        return super().dm(payload, attempt, expected_version)


class _AttemptProbe:
    def __init__(self):
        self.cancelled = []

    def cancel(self, error):
        self.cancelled.append(error)


class _CoordinatorOwnerProbe:
    def __init__(self, permit):
        self.permit = permit
        self.stop = threading.Event()
        self.finish_calls = 0

    def finish(self):
        self.finish_calls += 1
        return True


class _CoordinatorAuthorityProbe:
    def __init__(self):
        self.released = []

    def release_coordinator_execution(self, permit):
        self.released.append(permit)
        return True


class _CoordinatorHostProbe:
    execution_fenced = True

    def __init__(self, error):
        self.error: BaseException | None = error
        self.close_seen = threading.Event()
        self.close_calls = 0
        self.cleanup_pending = True
        self._pending_threads = []
        self._attempt = None

    def close(self):
        self.close_calls += 1
        self.close_seen.set()
        if self.error is not None:
            raise self.error
        self.cleanup_pending = False


class _LifecycleGateway:
    def __init__(self):
        self.dm_calls = []
        self.retired_dm_calls = []
        self.close_calls = 0
        self.retired = threading.Event()

    def version(self):
        return 'a' * 64

    def dm(self, payload, attempt, expected_version):
        call = (payload, attempt, expected_version)
        self.dm_calls.append(call)
        if self.retired.is_set():
            self.retired_dm_calls.append(call)
        return {'response_raw': 'synthetic-raw', 'response': 'synthetic-response'}

    def close(self):
        self.close_calls += 1
        self.retired.set()


class _LifecycleWorld:
    def __init__(self, root: Any, parent: Any):
        self.root = root
        self.parent = parent
        self.current_entry = parent

    def _scoped_coordinator_attempt(self):
        return self.root

    def _scoped_entry_budget(self):
        return self.current_entry

    def _scoped_attempt(self):
        return None

    def _scoped_coordinator(self):
        return self.root.permit

    def snapshot(self):
        return {'status': 'running'}

    def pending_lifecycle_jobs(self):
        return ['synthetic-job']

    @contextmanager
    def _entry_budget(self, entry):
        previous = self.current_entry
        self.current_entry = entry
        try:
            yield
        finally:
            self.current_entry = previous


class _LifecycleAdjudicator:
    def __init__(self, world, prepared):
        self.world = world
        self.prepared = prepared

    def prepare_lifecycle(self, job_id, service_version):
        self.prepared.set()
        return {
            'status': 'pending',
            'request': {'job_id': job_id},
            'request_sha256': 'b' * 64,
        }

    def preview_lifecycle(self, job_id, request_sha256, response_raw, response):
        return {'status': 'completed', 'result': {'decision_sha256': 'c' * 64}}

    def commit_lifecycle(self, job_id, request_sha256, response_raw, response,
                         *, decision_sha256):
        return {'job_id': job_id, 'decision_sha256': decision_sha256}


def _bare_close_host(*, router=None, gateway=None, attempt=None):
    host = cast(Any, object.__new__(ActorHost))
    host.provider_router = router
    host.real_gateway = gateway
    host._worker_lock = threading.RLock()
    host._stop_lock = threading.RLock()
    host._lock = threading.RLock()
    host._process = None
    host._responses = queue.Queue()
    host._readers = []
    host._stop_worker = lambda: None
    host._closing = threading.Event()
    host._closed = False
    host._provider_cleanup_pending = None
    host._provider_generation = 0
    host._provider_dispatches = 0
    host._provider_dispatch_leases = []
    host._provider_closed_gateways = []
    host._providers_retired = False
    host._worker_cleanup_pending = False
    host.cleanup_pending = False
    host._local = threading.local()
    host._authority = None
    host._pending_threads = []
    host._lease_cleanup_pending = False
    host._lease_cleanups = []
    host.execution_policy = ExecutionPolicy()
    host._attempt = attempt
    host._lifecycle_active = None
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
        router.close()
        self.assertEqual(gateway.closed, 1)

        missing_dm = ProviderRouter('real', roles=adapter)
        with self.assertRaisesRegex(ProviderFault, 'REAL_UNCONFIGURED'):
            missing_dm.dm({}, None, None)
        with self.assertRaisesRegex(ValueError, 'REAL_PI_FALLBACK_FORBIDDEN'):
            ProviderRouter('real', roles=adapter, dm=adapter,
                           pi=object())

    def test_router_deduplicates_pending_resource_identity_for_distinct_real_wrappers(self):
        gateway = _NonIdempotentGateway()
        roles = RealProviderAdapter(gateway)
        dm = RealProviderAdapter(gateway)
        router = ProviderRouter('real', roles=roles, dm=dm)

        self.assertEqual(len(router._close_pending), 1)
        router.close()
        self.assertEqual(gateway.closed, 1)
        self.assertTrue(router.closed)
        self.assertFalse(router.cleanup_pending)
        router.close()
        self.assertEqual(gateway.closed, 1)

        gateway = _NonIdempotentGateway()
        roles = RealProviderAdapter(gateway)
        dm = RealProviderAdapter(gateway)
        router = ProviderRouter('real', roles=roles, dm=dm)
        self.assertEqual(router.close_resource(dm), 'closed')
        self.assertEqual(len(router._close_pending), 0)
        self.assertEqual(gateway.closed, 1)
        self.assertFalse(router.cleanup_pending)
        router.close()
        self.assertEqual(gateway.closed, 1)

    def test_coordinator_close_finishes_common_teardown_after_host_cleanup_error(self):
        original = RuntimeError('synthetic provider cleanup failure')
        host = _CoordinatorHostProbe(original)
        coordinator = cast(Any, Coordinator(object(), host))
        authority = _CoordinatorAuthorityProbe()
        permit = CoordinatorPermit('synthetic-world', 'synthetic-owner', 1)
        owner = _CoordinatorOwnerProbe(permit)
        coordinator._authority = authority
        coordinator._owner_attempt = owner

        release_worker = threading.Event()
        worker_started = threading.Event()

        def worker_body():
            worker_started.set()
            release_worker.wait(3)

        coordinator.worker = threading.Thread(target=worker_body,
                                               name='synthetic-coordinator-worker')
        coordinator.worker.start()
        self.assertTrue(worker_started.wait(3))
        close_errors = []

        def close():
            try:
                coordinator.close()
            except BaseException as error:
                close_errors.append(error)

        close_thread = threading.Thread(target=close)
        close_thread.start()
        try:
            self.assertTrue(host.close_seen.wait(3))
            self.assertTrue(coordinator.worker.is_alive())
        finally:
            release_worker.set()
            close_thread.join(3)

        self.assertFalse(close_thread.is_alive())
        self.assertFalse(coordinator.worker.is_alive())
        self.assertIs(close_errors[0], original)
        self.assertEqual(owner.finish_calls, 1)
        self.assertEqual(authority.released, [permit])
        self.assertIsNone(coordinator._owner_attempt)
        self.assertTrue(coordinator.cleanup_pending)
        self.assertEqual(host.close_calls, 1)

        host.error = None
        coordinator.close()
        self.assertEqual(host.close_calls, 2)
        self.assertFalse(coordinator.cleanup_pending)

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

        roles.close_error = None
        router.close()
        router.close()
        self.assertEqual(events, ['roles', 'dm', 'roles'])
        self.assertEqual(roles.closed, 2)
        self.assertEqual(dm.closed, 1)

    def test_unconfigured_real_router_fails_before_any_adapter_call(self):
        router = ProviderRouter('real')
        with self.assertRaisesRegex(ProviderFault, 'REAL_UNCONFIGURED'):
            router.role({}, None)
        with self.assertRaisesRegex(ProviderFault, 'REAL_UNCONFIGURED'):
            router.dm({}, None, None)

    def test_bound_real_router_blocks_legacy_pi_start_fallback(self):
        host = _bare_close_host(gateway=object())
        host._start = lambda: self.fail('real route must not start Pi')
        host.bind_provider_router(ProviderRouter('real'))
        with self.assertRaisesRegex(ProviderFault, 'REAL_UNCONFIGURED'):
            host._request({'synthetic': True})

    def test_closing_real_host_rejects_late_request_without_starting_pi(self):
        gateway = _Gateway()
        host = _bare_close_host(router=ProviderRouter('real'), gateway=gateway)
        host._start = lambda: self.fail('real shutdown must not start Pi')
        host._closing.set()
        host._take_provider_ownership()
        for payload in ({'synthetic': 'late'}, {'op': 'close'}):
            with self.subTest(payload=payload), self.assertRaisesRegex(
                    ActorRunError, 'ACTOR_EXECUTION_CANCELLED'):
                host._request(payload)

    def test_attempt_call_race_after_owner_transfer_never_falls_back_to_pi(self):
        ready = threading.Event()
        enter_request = threading.Event()
        request_entered = threading.Event()
        owners_transferred = threading.Event()
        finish_cleanup = threading.Event()
        request_errors = []
        caller_errors = []
        close_errors = []
        pi_starts = []
        gateway = _Gateway()
        adapter = RealProviderAdapter(gateway)
        attempt = Attempt(None, ExecutionPolicy())
        host = _bare_close_host(router=ProviderRouter('real', roles=adapter, dm=adapter),
                                gateway=gateway, attempt=attempt)

        @contextmanager
        def actor_scope(captured):
            self.assertIs(captured, attempt)
            ready.set()  # Attempt.call's provider-thread check has already passed.
            if not enter_request.wait(3):
                raise AssertionError('synthetic request gate timed out')
            yield

        host._authority = SimpleNamespace(_actor_attempt=actor_scope)
        original_close = gateway.close

        def close_gateway():
            self.assertIsNone(host.provider_router)
            self.assertIsNone(host.real_gateway)
            owners_transferred.set()
            if not finish_cleanup.wait(3):
                raise AssertionError('synthetic cleanup gate timed out')
            original_close()

        def forbidden_start():
            pi_starts.append(True)
            raise AssertionError('real shutdown must not start Pi')

        def late_request():
            request_entered.set()
            try:
                return host._request({'synthetic': 'late'})
            except BaseException as error:
                request_errors.append(error)
                raise

        def caller():
            try:
                attempt.call(host, late_request)
            except BaseException as error:
                caller_errors.append(error)

        def closer():
            try:
                host.close()
            except BaseException as error:
                close_errors.append(error)

        gateway.close = close_gateway
        host._start = forbidden_start
        call_thread = threading.Thread(target=caller)
        close_thread = threading.Thread(target=closer)
        call_thread.start()
        try:
            self.assertTrue(ready.wait(3))
            close_thread.start()
            self.assertTrue(owners_transferred.wait(3))
            self.assertTrue(host._closing.is_set())
            enter_request.set()
            self.assertTrue(request_entered.wait(3))
        finally:
            enter_request.set()
            finish_cleanup.set()
            call_thread.join(3)
            if close_thread.ident is not None:
                close_thread.join(3)
            for thread in attempt.calls:
                thread.join(3)

        self.assertFalse(call_thread.is_alive())
        self.assertFalse(close_thread.is_alive())
        self.assertFalse(any(thread.is_alive() for thread in attempt.calls))
        self.assertEqual(close_errors, [])
        self.assertEqual(pi_starts, [])
        self.assertEqual(len(request_errors), 1)
        self.assertIsInstance(request_errors[0], ActorRunError)
        self.assertEqual(request_errors[0].code, 'ACTOR_EXECUTION_CANCELLED')
        self.assertEqual(caller_errors, [attempt.failure])
        self.assertEqual(gateway.role_calls, [])
        self.assertEqual(gateway.closed, 1)
        self.assertTrue(host._closed)

    def test_router_capture_after_close_fails_before_adapter_dispatch(self):
        entered = threading.Event()
        release = threading.Event()
        request_errors = []
        gateway = _Gateway()
        adapter = RealProviderAdapter(gateway)

        class DelayedRouter(ProviderRouter):
            def role(self, request, attempt=None):
                entered.set()
                if not release.wait(3):
                    raise AssertionError('synthetic dispatch gate timed out')
                return super().role(request, attempt)

        router = DelayedRouter('real', roles=adapter)
        host = _bare_close_host(router=router, gateway=gateway)

        def request():
            try:
                host._request({'synthetic': 'late'})
            except BaseException as error:
                request_errors.append(error)

        request_thread = threading.Thread(target=request)
        request_thread.start()
        try:
            self.assertTrue(entered.wait(3))
            host.close()
        finally:
            release.set()
            request_thread.join(3)

        self.assertFalse(request_thread.is_alive())
        self.assertEqual(len(request_errors), 1)
        self.assertIsInstance(request_errors[0], ProviderFault)
        self.assertEqual(request_errors[0].code, 'PROVIDER_ROUTER_CLOSED')
        self.assertEqual(gateway.role_calls, [])
        self.assertTrue(host._closed)

    def test_router_close_resource_retires_capture_gap_before_adapter_dispatch(self):
        for kind in ('role', 'dm'):
            with self.subTest(kind=kind):
                gateway = _Gateway()
                adapter = RealProviderAdapter(gateway)
                router = ProviderRouter('real', roles=adapter, dm=adapter)
                captured = threading.Event()
                release = threading.Event()
                request_errors = []
                original_capture = router._capture

                def delayed_capture(route):
                    result = original_capture(route)
                    captured.set()
                    if not release.wait(3):
                        raise AssertionError('synthetic capture gate timed out')
                    return result

                router._capture = delayed_capture

                def request():
                    try:
                        if kind == 'role':
                            router.role({'synthetic': 'late'}, None)
                        else:
                            router.dm({'synthetic': 'late'}, None, 'v')
                    except BaseException as error:
                        request_errors.append(error)

                request_thread = threading.Thread(target=request)
                request_thread.start()
                try:
                    self.assertTrue(captured.wait(3))
                    self.assertEqual(router.close_resource(gateway), 'closed')
                finally:
                    release.set()
                    request_thread.join(3)

                self.assertFalse(request_thread.is_alive())
                self.assertEqual(len(request_errors), 1)
                self.assertIsInstance(request_errors[0], ProviderFault)
                self.assertEqual(request_errors[0].code, 'PROVIDER_ROUTER_CLOSED')
                self.assertEqual(gateway.role_calls, [])
                self.assertEqual(gateway.dm_calls, [])
                router.close()
                self.assertTrue(router.closed)

    def test_router_close_resource_rejects_delayed_method_lookup_after_route_retirement(self):
        adapter = _BoundaryAdapter()
        router = ProviderRouter('real', roles=adapter)
        begin_seen = threading.Event()
        errors = []
        original_begin = router._begin_dispatch

        def begin_dispatch(captured, generation):
            lease = original_begin(captured, generation)
            begin_seen.set()
            return lease

        router._begin_dispatch = begin_dispatch

        def dispatch():
            try:
                router.role({'synthetic': 'retired'}, None)
            except BaseException as error:
                errors.append(error)

        dispatch_thread = threading.Thread(target=dispatch)
        dispatch_thread.start()
        try:
            self.assertTrue(begin_seen.wait(3))
            self.assertTrue(adapter.role_lookup.wait(3))
            self.assertEqual(router.close_resource(adapter), 'blocked')
            self.assertTrue(router.cleanup_pending)
            self.assertEqual(adapter.calls, [])
            self.assertEqual(adapter.closed, 0)
        finally:
            adapter.release_lookup.set()
            dispatch_thread.join(3)

        self.assertFalse(dispatch_thread.is_alive())
        self.assertEqual(len(errors), 1)
        self.assertIsInstance(errors[0], ProviderFault)
        self.assertEqual(errors[0].code, 'PROVIDER_ROUTER_CLOSED')
        self.assertEqual(adapter.calls, [])
        self.assertEqual(adapter.closed, 0)
        self.assertTrue(router.cleanup_pending)

        router.close()
        self.assertEqual(adapter.closed, 1)
        self.assertTrue(router.closed)
        self.assertFalse(router.cleanup_pending)

    def test_router_close_defers_adapter_until_captured_role_or_dm_crosses_boundary(self):
        for kind in ('role', 'dm'):
            with self.subTest(kind=kind):
                adapter = _BoundaryAdapter()
                router = ProviderRouter('real', roles=adapter, dm=adapter)
                errors = []

                def dispatch():
                    try:
                        if kind == 'role':
                            router.role({'synthetic': 'boundary'}, None)
                        else:
                            router.dm({'synthetic': 'boundary'}, None, 'v')
                    except BaseException as error:
                        errors.append(error)

                dispatch_thread = threading.Thread(target=dispatch)
                dispatch_thread.start()
                lookup = adapter.role_lookup if kind == 'role' else adapter.dm_lookup
                self.assertTrue(lookup.wait(3))

                close_errors = []
                close_done = threading.Event()

                def close():
                    try:
                        router.close()
                    except BaseException as error:
                        close_errors.append(error)
                    finally:
                        close_done.set()

                close_thread = threading.Thread(target=close)
                close_thread.start()
                try:
                    self.assertTrue(close_done.wait(1))
                    self.assertEqual(close_errors, [])
                    self.assertEqual(adapter.closed, 0)
                    self.assertTrue(router.cleanup_pending)
                    self.assertFalse(router.closed)
                finally:
                    adapter.release_lookup.set()
                    dispatch_thread.join(3)
                    close_thread.join(3)

                self.assertFalse(dispatch_thread.is_alive())
                self.assertFalse(close_thread.is_alive())
                self.assertEqual(errors, [])
                self.assertEqual(len(adapter.calls), 1)
                router.close()
                self.assertEqual(adapter.closed, 1)
                self.assertFalse(router.cleanup_pending)
                self.assertTrue(router.closed)

    def test_direct_gateway_capture_after_close_fails_before_role_or_dm_dispatch(self):
        for kind in ('role', 'dm'):
            with self.subTest(kind=kind):
                entered = threading.Event()
                release = threading.Event()
                request_errors = []
                gateway = _Gateway()
                host = _bare_close_host(gateway=gateway)
                original_dispatch = host._dispatch_real_gateway

                def delayed_dispatch(captured, generation, route, *args):
                    entered.set()
                    if not release.wait(3):
                        raise AssertionError('synthetic dispatch gate timed out')
                    return original_dispatch(captured, generation, route, *args)

                host._dispatch_real_gateway = delayed_dispatch

                def request():
                    try:
                        if kind == 'role':
                            host._request({'synthetic': 'late'})
                        else:
                            host._dispatch_real_gateway(
                                gateway, 0, 'dm', {'synthetic': 'late'}, None, 'v')
                    except BaseException as error:
                        request_errors.append(error)

                request_thread = threading.Thread(target=request)
                request_thread.start()
                try:
                    self.assertTrue(entered.wait(3))
                    host.close()
                finally:
                    release.set()
                    request_thread.join(3)

                self.assertFalse(request_thread.is_alive())
                self.assertEqual(len(request_errors), 1)
                self.assertIsInstance(request_errors[0], ActorRunError)
                self.assertEqual(request_errors[0].code, 'ACTOR_EXECUTION_CANCELLED')
                self.assertEqual(gateway.role_calls, [])
                self.assertEqual(gateway.dm_calls, [])
                self.assertEqual(gateway.closed, 1)
                self.assertTrue(host._closed)

    def test_direct_gateway_close_waits_for_role_or_dm_lookup_boundary(self):
        for kind in ('role', 'dm'):
            with self.subTest(kind=kind):
                gateway = _BoundaryGateway()
                host = _bare_close_host(gateway=gateway)
                errors = []

                def dispatch():
                    try:
                        if kind == 'role':
                            host._request({'synthetic': 'boundary'})
                        else:
                            host._dispatch_real_gateway(
                                gateway, 0, 'dm', {'synthetic': 'boundary'}, None, 'v')
                    except BaseException as error:
                        errors.append(error)

                dispatch_thread = threading.Thread(target=dispatch)
                dispatch_thread.start()
                lookup = gateway.role_lookup if kind == 'role' else gateway.dm_lookup
                self.assertTrue(lookup.wait(3))

                close_errors = []
                close_done = threading.Event()

                def close():
                    try:
                        host.close()
                    except BaseException as error:
                        close_errors.append(error)
                    finally:
                        close_done.set()

                close_thread = threading.Thread(target=close)
                close_thread.start()
                try:
                    self.assertFalse(close_done.wait(.2))
                    self.assertEqual(gateway.closed, 0)
                finally:
                    gateway.release_lookup.set()
                    dispatch_thread.join(3)
                    close_thread.join(3)

                self.assertFalse(dispatch_thread.is_alive())
                self.assertFalse(close_thread.is_alive())
                self.assertEqual(errors, [])
                self.assertEqual(close_errors, [])
                self.assertEqual(gateway.closed, 1)
                self.assertTrue(host._closed)
                self.assertFalse(host.cleanup_pending)

    def test_lifecycle_cancel_and_router_close_close_real_gateway_once(self):
        gateway = _Gateway()
        adapter = RealProviderAdapter(gateway)
        router = ProviderRouter('real', roles=adapter, dm=adapter)
        host = _bare_close_host(router=router, gateway=gateway)
        root = object()
        host._lifecycle_active = (root, None, gateway)

        host.close()

        self.assertEqual(gateway.closed, 1)
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)
        self.assertTrue(router.closed)
        host.close()
        self.assertEqual(gateway.closed, 1)

    def test_lifecycle_router_close_failure_still_runs_common_host_teardown(self):
        gateway = _Gateway(close_error=RuntimeError('synthetic lifecycle close failure'))
        adapter = RealProviderAdapter(gateway)
        router = ProviderRouter('real', roles=adapter, dm=adapter)
        worker_stops = []
        host = _bare_close_host(router=router, gateway=gateway)
        host._lifecycle_active = (object(), None, gateway)
        host._stop_worker = lambda: worker_stops.append('worker')

        with self.assertRaisesRegex(RuntimeError, 'synthetic lifecycle close failure'):
            host.close()

        self.assertEqual(worker_stops, ['worker'])
        self.assertIsNone(host.provider_router)
        self.assertIsNone(host.real_gateway)
        self.assertTrue(host._providers_retired)
        self.assertFalse(host._closed)
        self.assertTrue(host.cleanup_pending)
        self.assertEqual(host._provider_cleanup_pending, (router, None))

        host._lifecycle_active = None
        gateway.close_error = None
        host.close()
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)
        self.assertIsNone(host._provider_cleanup_pending)

    def test_inflight_direct_dispatch_clears_successful_gateway_pending_cleanup(self):
        gateway = _BlockingGateway()
        host = _bare_close_host(gateway=gateway)
        root = object()
        host._lifecycle_active = (root, None, gateway)
        errors = []

        def dispatch():
            try:
                host._request({'synthetic': 'blocked'})
            except BaseException as error:
                errors.append(error)

        dispatch_thread = threading.Thread(target=dispatch)
        dispatch_thread.start()
        self.assertTrue(gateway.entered.wait(3))

        host.close()

        self.assertEqual(gateway.closed, 1)
        self.assertFalse(host._closed)
        self.assertTrue(host.cleanup_pending)
        self.assertEqual(host._provider_cleanup_pending, (None, gateway))

        gateway.release.set()
        dispatch_thread.join(3)
        self.assertFalse(dispatch_thread.is_alive())
        self.assertEqual(errors, [])
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)
        self.assertIsNone(host._provider_cleanup_pending)
        host.close()
        self.assertEqual(gateway.closed, 1)

    def test_inflight_lifecycle_dispatch_with_router_still_closes_gateway_once(self):
        gateway = _BlockingGateway()
        adapter = RealProviderAdapter(gateway)
        router = ProviderRouter('real', roles=adapter, dm=adapter)
        host = _bare_close_host(router=router, gateway=gateway)
        root = object()
        host._lifecycle_active = (root, None, gateway)
        errors = []

        def dispatch():
            try:
                host._dispatch_real_gateway(
                    gateway, 0, 'dm', {'synthetic': 'blocked'}, None, 'v')
            except BaseException as error:
                errors.append(error)

        dispatch_thread = threading.Thread(target=dispatch)
        dispatch_thread.start()
        self.assertTrue(gateway.entered.wait(3))

        host.close()

        self.assertEqual(gateway.closed, 1)
        self.assertFalse(host._closed)
        self.assertTrue(host.cleanup_pending)

        gateway.release.set()
        dispatch_thread.join(3)
        self.assertFalse(dispatch_thread.is_alive())
        self.assertEqual(errors, [])
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)
        host.close()
        self.assertEqual(gateway.closed, 1)

    def test_lifecycle_gateway_capture_after_close_fails_before_retired_dm_dispatch(self):
        prepared = threading.Event()
        dispatch_gate = threading.Event()
        release = threading.Event()
        gateway = _LifecycleGateway()
        policy = ExecutionPolicy()
        permit = CoordinatorPermit('synthetic-world', 'synthetic-owner', 1)
        world = _LifecycleWorld(None, None)
        adjudicator = _LifecycleAdjudicator(world, prepared)

        host = _bare_close_host(gateway=gateway)
        host.world = world
        host._authority = world
        host._storage = SimpleNamespace(host=host, world=world)
        host._bound_world_id = permit.world_id
        host.execution_policy = policy
        host.adjudicator = adjudicator

        original_check = LifecycleCallBudget.check

        def gated_check(budget):
            original_check(budget)
            if prepared.is_set() and not dispatch_gate.is_set():
                dispatch_gate.set()
                if not release.wait(3):
                    raise AssertionError('synthetic lifecycle dispatch gate timed out')

        @contextmanager
        def empty_scope(*args, **kwargs):
            yield

        resolve_errors = []
        close_errors = []

        def resolve():
            root = CoordinatorAttempt(world, permit, policy)
            parent = PreparationBudget(policy, host._closing, (root,))
            world.root = root
            world.parent = parent
            world.current_entry = parent
            try:
                host.resolve_lifecycle_jobs(root)
            except BaseException as error:
                resolve_errors.append(error)

        def close():
            try:
                host.close()
            except BaseException as error:
                close_errors.append(error)

        resolve_thread = threading.Thread(target=resolve)
        close_thread = None
        with patch.object(scheduler, 'source_lock', empty_scope), \
                patch.object(scheduler, 'lifecycle_scope', empty_scope), \
                patch.object(LifecycleCallBudget, 'check', gated_check):
            resolve_thread.start()
            try:
                self.assertTrue(dispatch_gate.wait(3), repr(resolve_errors))
                close_thread = threading.Thread(target=close)
                close_thread.start()
                self.assertTrue(gateway.retired.wait(3))
            finally:
                release.set()
                resolve_thread.join(3)
                if close_thread is not None:
                    close_thread.join(3)

        self.assertFalse(resolve_thread.is_alive())
        self.assertIsNotNone(close_thread)
        assert close_thread is not None
        self.assertFalse(close_thread.is_alive())
        self.assertEqual(close_errors, [])
        self.assertEqual(len(resolve_errors), 1)
        self.assertIsInstance(resolve_errors[0], ActorRunError)
        self.assertEqual(resolve_errors[0].code, 'ACTOR_EXECUTION_CANCELLED')
        self.assertEqual(gateway.dm_calls, [])
        self.assertEqual(gateway.retired_dm_calls, [])
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)

    def test_blocked_provider_call_does_not_hold_router_retirement_or_shutdown(self):
        adapter = _BlockingAdapter()
        router = ProviderRouter('real', roles=adapter)
        host = _bare_close_host(router=router)
        request_errors = []

        def request():
            try:
                host._request({'synthetic': 'blocked'})
            except BaseException as error:
                request_errors.append(error)

        request_thread = threading.Thread(target=request)
        request_thread.start()
        self.assertTrue(adapter.entered.wait(3))
        close_done = threading.Event()
        close_errors = []

        def closer():
            try:
                host.close()
            except BaseException as error:
                close_errors.append(error)
            finally:
                close_done.set()

        close_thread = threading.Thread(target=closer)
        close_thread.start()
        try:
            self.assertTrue(close_done.wait(1),
                            'shutdown must not wait for the provider call')
            self.assertTrue(adapter.close_seen.is_set())
            self.assertEqual(close_errors, [])
            self.assertFalse(host._closed)
            self.assertTrue(host.cleanup_pending)
            self.assertEqual(adapter.calls, 1)
        finally:
            adapter.release.set()
            request_thread.join(3)
            close_thread.join(3)

        self.assertFalse(request_thread.is_alive())
        self.assertFalse(close_thread.is_alive())
        self.assertEqual(request_errors, [])
        host.close()
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)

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

    def test_repeated_cleanup_failure_stays_pending_without_reclosing_successes(self):
        gateway = _Gateway()
        adapter = _FailingAdapter()
        router = ProviderRouter('real', roles=adapter)
        host = _bare_close_host(router=router, gateway=gateway,
                                attempt=_AttemptProbe())
        with self.assertRaisesRegex(RuntimeError, 'synthetic adapter close failure'):
            host.close()
        self.assertFalse(host._closed)
        self.assertIsNone(host.provider_router)
        self.assertIsNone(host.real_gateway)

        host._attempt = None  # act() may finish before close is retried.
        host._drain_lease_cleanups()
        self.assertTrue(host.cleanup_pending)
        with self.assertRaisesRegex(RuntimeError, 'synthetic adapter close failure'):
            host.close()
        self.assertFalse(host._closed)
        self.assertTrue(host.cleanup_pending)
        self.assertEqual(host._provider_cleanup_pending, (router, None))
        self.assertEqual(adapter.closed, 2)
        self.assertEqual(gateway.closed, 1)

    def test_active_close_retry_preserves_pending_owner_and_retries_failed_adapter(self):
        gateway = _Gateway()
        adapter = _RetryAdapter()
        dm = _RecordingAdapter('dm', [])
        router = ProviderRouter('real', roles=adapter, dm=dm)
        host = _bare_close_host(router=router, gateway=gateway,
                                attempt=_AttemptProbe())
        with self.assertRaisesRegex(RuntimeError, 'synthetic retryable adapter close failure'):
            host.close()
        self.assertFalse(host._closed)
        self.assertTrue(host.cleanup_pending)
        self.assertIsNone(host.provider_router)
        self.assertIsNone(host.real_gateway)
        self.assertEqual(host._provider_cleanup_pending, (router, None))
        self.assertEqual(adapter.closed, 1)
        self.assertEqual(dm.closed, 1)
        self.assertEqual(gateway.closed, 1)

        host._attempt = None
        host.close()
        host.close()
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)
        self.assertEqual(adapter.closed, 2)
        self.assertEqual(dm.closed, 1)
        self.assertEqual(gateway.closed, 1)

    def test_active_close_retries_failed_gateway_directly_or_via_its_adapter(self):
        for delegated in (False, True):
            with self.subTest(delegated=delegated):
                gateway = _Gateway(close_error=RuntimeError('synthetic gateway close failure'))
                roles = _RecordingAdapter('roles', [])
                dm = RealProviderAdapter(gateway) if delegated else None
                router = ProviderRouter('real', roles=roles, dm=dm)
                host = _bare_close_host(router=router, gateway=gateway,
                                        attempt=_AttemptProbe())
                with self.assertRaisesRegex(RuntimeError, 'synthetic gateway close failure'):
                    host.close()
                self.assertFalse(host._closed)
                self.assertTrue(host.cleanup_pending)
                self.assertEqual(host._provider_cleanup_pending,
                                 (router, None) if delegated else (None, gateway))
                gateway.close_error = None
                host._attempt = None
                host.close()
                host.close()
                self.assertTrue(host._closed)
                self.assertFalse(host.cleanup_pending)
                self.assertEqual(gateway.closed, 2)
                self.assertEqual(roles.closed, 1)

    def test_direct_stop_transfers_provider_ownership_before_later_close(self):
        gateway = _Gateway()
        adapter = RealProviderAdapter(gateway)
        router = ProviderRouter('real', roles=adapter, dm=adapter)
        close_calls = []
        original_close = router.close

        def close_router():
            close_calls.append(True)
            return original_close()

        router.close = close_router
        host = _bare_close_host(router=router, gateway=gateway)
        host._stop()
        self.assertIsNone(host.provider_router)
        self.assertIsNone(host.real_gateway)
        host._start = lambda: self.fail('retired real provider must not start Pi')
        with self.assertRaisesRegex(ActorRunError, 'ACTOR_EXECUTION_CANCELLED'):
            host._request({'synthetic': 'after-stop'})
        host._stop()
        host.close()
        host.close()
        self.assertEqual(close_calls, [True])
        self.assertEqual(gateway.closed, 1)
        self.assertTrue(host._closed)

    def test_act_failure_stop_then_close_does_not_double_close_provider(self):
        for cleanup_fails in (False, True):
            with self.subTest(cleanup_fails=cleanup_fails):
                gateway = _Gateway()
                adapter = _RetryAdapter(failures=int(cleanup_fails))
                router = ProviderRouter('real', roles=adapter,
                                        dm=RealProviderAdapter(gateway))
                host = _bare_close_host(router=router, gateway=gateway)
                original = ActorRunError('ACTOR_EXECUTION_CANCELLED')

                def fail_act(*args, **kwargs):
                    raise original

                host._act = fail_act
                with self.assertRaises(ActorRunError) as caught:
                    host.act('synthetic-person')
                self.assertIs(caught.exception, original)
                self.assertEqual(adapter.closed, 1)
                self.assertEqual(gateway.closed, 1)
                self.assertEqual(host.cleanup_pending, cleanup_fails)
                if cleanup_fails:
                    self.assertEqual(original.__notes__, ['Cleanup also failed: RuntimeError'])
                host.close()
                host.close()
                self.assertTrue(host._closed)
                self.assertFalse(host.cleanup_pending)
                self.assertEqual(adapter.closed, 2 if cleanup_fails else 1)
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

    def test_close_keeps_primary_cleanup_error_and_retries_all_failed_resources(self):
        primary = RuntimeError('synthetic roles close failure')
        roles = _RecordingAdapter('roles', [], close_error=primary)
        dm = _RecordingAdapter('dm', [], close_error=ValueError('synthetic dm close failure'))
        gateway = _Gateway(close_error=OSError('synthetic gateway close failure'))
        host = _bare_close_host(router=ProviderRouter('real', roles=roles, dm=dm),
                                gateway=gateway, attempt=_AttemptProbe())
        worker_calls = []

        def stop_worker():
            worker_calls.append(True)
            if len(worker_calls) == 1:
                raise LookupError('synthetic worker close failure')

        host._stop_worker = stop_worker
        with self.assertRaises(RuntimeError) as caught:
            host.close()
        self.assertIs(caught.exception, primary)
        self.assertEqual(primary.__notes__, ['Cleanup also failed: ValueError',
                                            'Cleanup also failed: OSError',
                                            'Cleanup also failed: LookupError'])
        self.assertFalse(host._closed)
        self.assertTrue(host.cleanup_pending)
        roles.close_error = dm.close_error = gateway.close_error = None
        host.close()
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)
        self.assertEqual((roles.closed, dm.closed, gateway.closed), (2, 2, 2))

    def test_existing_scripted_worker_closes_gracefully_without_new_start(self):
        host = _bare_close_host()
        host.timeout = .1
        host.worker_exit_code = None
        requests = []

        class Process:
            returncode = None
            stdout = stderr = None

            def __init__(self):
                self.stdin = self

            def poll(self):
                return self.returncode

            def write(self, raw):
                request = json.loads(raw)
                requests.append(request)
                host._responses.put(json.dumps({'id': request['id'], 'ok': True}))
                self.returncode = 0

            def flush(self):
                pass

            def wait(self, timeout):
                return self.returncode

            def close(self):
                pass

            def terminate(self):
                raise AssertionError('graceful scripted close must not terminate')

        host._process = Process()
        host._stop_worker = ActorHost._stop_worker.__get__(host)
        host._start = lambda: self.fail('shutdown must never start a worker')
        host.close()
        host.close()
        self.assertEqual([request['op'] for request in requests], ['close'])
        self.assertTrue(host._closed)
        self.assertIsNone(host._process)
        self.assertEqual(host.worker_exit_code, 0)

    def test_failed_worker_stop_retains_original_process_for_retry(self):
        gateway = _Gateway()
        host = _bare_close_host(gateway=gateway, attempt=_AttemptProbe())

        class Process:
            stdin = stdout = stderr = None
            returncode = None
            stops = 0

            def poll(self):
                return self.returncode

            def terminate(self):
                self.stops += 1
                if self.stops == 1:
                    raise RuntimeError('synthetic process stop failure')
                self.returncode = 0

            def wait(self, timeout):
                return self.returncode

        process = Process()
        host._process = process
        host._stop_worker = ActorHost._stop_worker.__get__(host)
        with self.assertRaisesRegex(RuntimeError, 'synthetic process stop failure'):
            host.close()
        self.assertIs(host._process, process)
        self.assertTrue(host.cleanup_pending)
        self.assertFalse(host._closed)
        host.close()
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)
        self.assertIsNone(host._process)
        self.assertEqual(process.stops, 2)
        self.assertEqual(gateway.closed, 1)

    def test_close_retries_transient_lease_cleanup_before_marking_closed(self):
        class LeaseIssuer:
            def __init__(self):
                self.release_calls = 0

            def release_actor_execution(self, permit):
                self.release_calls += 1
                return self.release_calls > 1

        issuer = LeaseIssuer()
        finished_thread = threading.Thread(target=lambda: None)
        finished_thread.start()
        finished_thread.join()
        original = SimpleNamespace(thread=finished_thread, calls=[])
        host = _bare_close_host()
        host._lease_cleanups = [(issuer, object(), original)]
        host._lease_cleanup_pending = True
        host._refresh_cleanup_pending()

        host.close()

        self.assertEqual(issuer.release_calls, 1)
        self.assertFalse(host._closed)
        self.assertTrue(host.cleanup_pending)
        self.assertEqual(len(host._lease_cleanups), 1)

        host.close()

        self.assertEqual(issuer.release_calls, 2)
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)
        self.assertEqual(host._lease_cleanups, [])

    def test_close_retries_pending_provider_thread_before_marking_closed(self):
        entered = threading.Event()
        release = threading.Event()

        def provider_call():
            entered.set()
            release.wait(3)

        provider_thread = threading.Thread(target=provider_call)
        provider_thread.start()
        host = _bare_close_host()
        try:
            self.assertTrue(entered.wait(3))
            host._pending_threads = [provider_thread]
            host._refresh_cleanup_pending()

            host.close()

            self.assertFalse(host._closed)
            self.assertTrue(host.cleanup_pending)
            self.assertEqual(host._pending_threads, [provider_thread])
        finally:
            release.set()
            provider_thread.join(3)

        self.assertFalse(provider_thread.is_alive())
        host.close()
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)
        self.assertEqual(host._pending_threads, [])

    def test_close_keeps_live_attempt_provider_call_pending_until_quiescent(self):
        entered = threading.Event()
        release = threading.Event()
        caller_errors = []
        attempt = Attempt(None, ExecutionPolicy())
        host = _bare_close_host(attempt=attempt)

        @contextmanager
        def actor_scope(captured):
            self.assertIs(captured, attempt)
            yield

        host._authority = SimpleNamespace(_actor_attempt=actor_scope)

        def provider_call():
            entered.set()
            if not release.wait(3):
                raise AssertionError('synthetic attempt provider gate timed out')
            return {'route': 'blocked'}

        def caller():
            try:
                attempt.call(host, provider_call)
            except BaseException as error:
                caller_errors.append(error)

        caller_thread = threading.Thread(target=caller)
        caller_thread.start()
        try:
            self.assertTrue(entered.wait(3))
            host.close()
            self.assertFalse(host._closed)
            self.assertTrue(host.cleanup_pending)

            host.close()
            self.assertFalse(host._closed)
            self.assertTrue(host.cleanup_pending)
        finally:
            release.set()
            caller_thread.join(3)

        self.assertFalse(caller_thread.is_alive())
        self.assertEqual(len(caller_errors), 1)
        self.assertIsInstance(caller_errors[0], ActorRunError)
        host._attempt = None
        host.close()
        self.assertTrue(host._closed)
        self.assertFalse(host.cleanup_pending)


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

    def test_usage_journal_rejects_oversized_first_append_without_writing(self):
        event = dict(event='request_started', kind='roles',
                     request_id='c' * 32, request_index=1,
                     input_tokens=None, output_tokens=None, cost=None,
                     billing_status='UNKNOWN')
        encoded = (json.dumps(event, sort_keys=True, ensure_ascii=False,
                              separators=(',', ':')) + '\n').encode('utf-8')
        for bound in (1, len(encoded) - 1):
            with self.subTest(bound=bound), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / 'missing-parent' / 'usage.jsonl'
                journal = UsageJournal(path, max_bytes=bound)
                with self.assertRaisesRegex(UsageJournalError, 'USAGE_FILE_LIMIT'):
                    journal.append(event)
                self.assertFalse(path.exists())
                self.assertFalse(path.parent.exists())
                self.assertEqual(journal.rows(), [])

    def test_usage_journal_exact_first_append_limit_preserves_duplicate_and_next_bound(self):
        event = dict(event='request_started', kind='roles',
                     request_id='c' * 32, request_index=1,
                     input_tokens=None, output_tokens=None, cost=None,
                     billing_status='UNKNOWN')
        encoded = (json.dumps(event, sort_keys=True, ensure_ascii=False,
                              separators=(',', ':')) + '\n').encode('utf-8')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'usage.jsonl'
            journal = UsageJournal(path, max_bytes=len(encoded))
            self.assertTrue(journal.append(event)['written'])
            self.assertTrue(journal.append(dict(event))['duplicate'])
            self.assertEqual(path.read_bytes(), encoded)
            with self.assertRaisesRegex(UsageJournalError, 'USAGE_FILE_LIMIT'):
                journal.append(dict(event, request_id='d' * 32))
            self.assertEqual(path.read_bytes(), encoded)
            self.assertEqual(journal.rows(), [event])

    def test_usage_journal_rechecks_symlink_before_each_append(self):
        first = dict(event='request_started', kind='roles',
                     request_id='e' * 32, request_index=1,
                     input_tokens=None, output_tokens=None, cost=None,
                     billing_status='UNKNOWN')
        second = dict(first, request_id='f' * 32)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'provider-usage.jsonl'
            journal = UsageJournal(path)
            self.assertTrue(journal.append(first)['written'])

            target = Path(directory) / 'synthetic-target.jsonl'
            target.write_bytes(b'SYNTHETIC_TARGET_SENTINEL\n')
            path.unlink()
            path.symlink_to(target)

            with self.assertRaisesRegex(UsageJournalError, 'INVALID_USAGE_FILE'):
                journal.append(second)
            self.assertTrue(path.is_symlink())
            self.assertEqual(target.read_bytes(), b'SYNTHETIC_TARGET_SENTINEL\n')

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
