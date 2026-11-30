"""Explicit provider routing seam for real services and the offline Pi worker.

A real router has independent role and DM adapter slots and never falls back to
Pi when either slot is absent. The scripted router is a separate mode, so tests
can prove that an unconfigured real route performs no provider call.
"""
from threading import RLock
from typing import Protocol

from .real_provider import ProviderFault

ROLE_ROUTE = 'roles'
DM_ROUTE = 'dm'
REAL_MODE = 'real'
SCRIPTED_PI_MODE = 'scripted-pi'


class ProviderAdapter(Protocol):
    name: str

    def role(self, request, attempt=None): ...

    def dm(self, payload, attempt=None, expected_version=None): ...

    def close(self): ...


class RealProviderAdapter:
    """Adapter around the already-bounded RealGateway."""
    name = 'real-gateway'

    def __init__(self, gateway):
        if gateway is None or not all(callable(getattr(gateway, name, None))
                                      for name in ('role', 'dm')):
            raise ValueError('INVALID_REAL_PROVIDER_ADAPTER')
        self.gateway = gateway
        self._close_lock = RLock()
        self._closed = False

    def role(self, request, attempt=None):
        return self.gateway.role(request, attempt)

    def dm(self, payload, attempt=None, expected_version=None):
        return self.gateway.dm(payload, attempt, expected_version)

    def close(self):
        with self._close_lock:
            if self._closed:
                return
            closer = getattr(self.gateway, 'close', None)
            if closer is not None:
                closer()
            self._closed = True


class PiProviderAdapter:
    """Offline Pi seam; the injected callable is the only provider boundary."""
    name = 'scripted-pi'

    def __init__(self, role_call, *, dm_call=None, close_call=None):
        if not callable(role_call) or (dm_call is not None and not callable(dm_call)):
            raise ValueError('INVALID_PI_PROVIDER_ADAPTER')
        self._role_call = role_call
        self._dm_call = dm_call
        self._close_call = close_call

    def role(self, request, attempt=None):
        return self._role_call(request, attempt)

    def dm(self, payload, attempt=None, expected_version=None):
        if self._dm_call is None:
            raise ProviderFault('PI_DM_UNAVAILABLE')
        return self._dm_call(payload, attempt, expected_version)

    def close(self):
        if self._close_call is not None:
            self._close_call()


class _DispatchLease:
    __slots__ = ('router', 'adapter', 'state')

    def __init__(self, router, adapter):
        self.router = router
        self.adapter = adapter
        self.state = 'admitted'

    def admit_call(self):
        with self.router._close_lock:
            if (self.state != 'admitted'
                    or self.router._route_retired_locked(self.adapter)):
                raise ProviderFault('PROVIDER_ROUTER_CLOSED')
            # Router-wide retirement may happen after admission. The adapter
            # remains owned by this lease until the call boundary is crossed.
            self.state = 'invoking'


class ProviderRouter:
    """Route role and DM requests without implicit provider substitution."""
    def __init__(self, mode, *, roles=None, dm=None, pi=None):
        if mode not in (REAL_MODE, SCRIPTED_PI_MODE):
            raise ValueError('INVALID_PROVIDER_MODE')
        if mode == REAL_MODE and pi is not None:
            raise ValueError('REAL_PI_FALLBACK_FORBIDDEN')
        if mode == SCRIPTED_PI_MODE and (roles is not None or dm is not None):
            raise ValueError('SCRIPTED_REAL_ROUTE_FORBIDDEN')
        if mode == SCRIPTED_PI_MODE and pi is None:
            raise ValueError('PI_PROVIDER_REQUIRED')
        self.mode = mode
        self.roles = roles
        self.dm_adapter = dm
        self.pi = pi
        pending = []
        for adapter in (roles, dm, pi):
            if adapter is not None and not any(
                    self._same_resource(adapter, existing) for existing in pending):
                pending.append(adapter)
        self._close_lock = RLock()
        self._cleanup_lock = RLock()
        self._close_pending = tuple(pending)
        self._generation = 0
        self._dispatches = 0
        self._dispatch_leases = set()
        self._deferred_resources = []
        self._retired_adapters = []
        self._retired = False
        self._closed = False

    @property
    def real(self):
        return self.mode == REAL_MODE

    def _missing(self, kind):
        raise ProviderFault('REAL_UNCONFIGURED' if self.real
                            else 'PI_PROVIDER_UNAVAILABLE')

    def _route_retired_locked(self, adapter):
        return any(item is adapter for item in self._retired_adapters)

    def _retire_route_locked(self, adapter):
        if not self._route_retired_locked(adapter):
            self._retired_adapters.append(adapter)

    def _route(self, kind):
        if self._retired or self._closed:
            raise ProviderFault('PROVIDER_ROUTER_CLOSED')
        if kind == ROLE_ROUTE:
            adapter = self.roles if self.real else self.pi
        elif kind == DM_ROUTE:
            adapter = self.dm_adapter if self.real else self.pi
        else:
            raise ProviderFault('INVALID_PROVIDER_ROUTE')
        if adapter is None:
            self._missing(kind)
        if self._route_retired_locked(adapter):
            raise ProviderFault('PROVIDER_ROUTER_CLOSED')
        return adapter

    def _capture(self, kind):
        with self._close_lock:
            return self._route(kind), self._generation

    def _begin_dispatch(self, adapter, generation):
        """Fence a captured route immediately before the adapter call.

        The close lock protects the route state and the pre-invocation lease.
        The lease lets cancellation retire the router without closing an
        adapter whose captured call has not crossed its invocation boundary.
        """
        with self._close_lock:
            if (self._retired or self._closed
                    or generation != self._generation
                    or self._route_retired_locked(adapter)):
                raise ProviderFault('PROVIDER_ROUTER_CLOSED')
            lease = _DispatchLease(self, adapter)
            self._dispatch_leases.add(lease)
            self._dispatches += 1
            return lease

    def _end_dispatch(self, lease):
        with self._close_lock:
            if lease in self._dispatch_leases:
                self._dispatch_leases.remove(lease)
                self._dispatches -= 1
            if (self._retired and not self._close_pending
                    and self._dispatches == 0):
                self._closed = True

    @staticmethod
    def _resource_for(value):
        resource = getattr(value, 'gateway', value)
        return value if resource is None else resource

    @classmethod
    def _same_resource(cls, left, right):
        return cls._resource_for(left) is cls._resource_for(right)

    @classmethod
    def _owns_resource(cls, adapter, resource):
        return cls._same_resource(adapter, resource)

    def _has_admitted_resource_lease_locked(self, resource):
        return any(lease.state == 'admitted'
                   and self._same_resource(lease.adapter, resource)
                   for lease in self._dispatch_leases)

    def _is_deferred_locked(self, adapter):
        return any(self._owns_resource(adapter, resource)
                   for resource in self._deferred_resources)

    def defer_close(self, resource):
        """Keep a resource-owned adapter pending across a direct call fence."""
        with self._cleanup_lock:
            with self._close_lock:
                if not any(self._same_resource(item, resource)
                           for item in self._deferred_resources):
                    self._deferred_resources.append(resource)

    def release_deferred_close(self, resource):
        with self._cleanup_lock:
            with self._close_lock:
                self._deferred_resources = [
                    item for item in self._deferred_resources
                    if not self._same_resource(item, resource)]

    def close_resource(self, resource):
        """Cancel one owned resource without closing unrelated routes.

        Returns ``closed`` when an owned adapter was closed, ``blocked`` when
        an admitted pre-invocation lease still protects it, and ``missing``
        when this router does not own the resource.
        """
        with self._cleanup_lock:
            with self._close_lock:
                all_adapters = tuple(adapter for adapter in
                                     (self.roles, self.dm_adapter, self.pi)
                                     if adapter is not None)
                owned_adapters = tuple(adapter for adapter in all_adapters
                                       if self._owns_resource(adapter, resource))
                if not owned_adapters:
                    return 'missing'
                if self._closed:
                    return 'closed'
                for adapter in owned_adapters:
                    # Invalidate the captured route before any successful close
                    # removes its adapter from cleanup bookkeeping. This fences
                    # the capture-to-_begin_dispatch gap.
                    self._retire_route_locked(adapter)
                adapters = tuple(adapter for adapter in self._close_pending
                                 if self._same_resource(adapter, resource)
                                 and not self._has_admitted_resource_lease_locked(adapter)
                                 and not self._is_deferred_locked(adapter))
                if not adapters:
                    blocked = any(self._same_resource(adapter, resource)
                                  for adapter in self._close_pending)
                    return 'blocked' if blocked else 'closed'
            failures = []
            for adapter in adapters:
                closer = getattr(adapter, 'close', None)
                if closer is None:
                    succeeded = True
                else:
                    try:
                        closer()
                    except BaseException as error:
                        failures.append(error)
                        succeeded = False
                    else:
                        succeeded = True
                if succeeded:
                    with self._close_lock:
                        self._close_pending = tuple(
                            item for item in self._close_pending if item is not adapter)
            with self._close_lock:
                if (self._retired and not self._close_pending
                        and self._dispatches == 0):
                    self._closed = True
                blocked = any(any(adapter is owned for owned in owned_adapters)
                              for adapter in self._close_pending)
            if failures:
                primary = failures[0]
                for cleanup_error in failures[1:]:
                    primary.add_note('Cleanup also failed: ' + type(cleanup_error).__name__)
                raise primary
            return 'blocked' if blocked else 'closed'

    def _invoke(self, adapter, lease, method, *args):
        target = getattr(adapter, method)
        lease.admit_call()
        return target(*args)

    def _dispatch(self, kind, call):
        adapter, generation = self._capture(kind)
        lease = self._begin_dispatch(adapter, generation)
        try:
            return call(adapter, lease)
        finally:
            self._end_dispatch(lease)

    def role(self, request, attempt=None):
        return self._dispatch(
            ROLE_ROUTE,
            lambda adapter, lease: self._invoke(
                adapter, lease, 'role', request, attempt))

    def dm(self, payload, attempt=None, expected_version=None):
        return self._dispatch(
            DM_ROUTE,
            lambda adapter, lease: self._invoke(
                adapter, lease, 'dm', payload, attempt, expected_version))

    def retire(self):
        """Reject new dispatches before teardown closes owned adapters."""
        with self._close_lock:
            if not self._retired:
                self._retired = True
                self._generation += 1

    @property
    def closed(self):
        with self._close_lock:
            return self._closed

    @property
    def cleanup_pending(self):
        with self._close_lock:
            return bool(self._close_pending or self._dispatches)

    def snapshot(self):
        def name(adapter):
            value = getattr(adapter, 'name', None)
            return value if type(value) is str and value else 'custom'
        if self.real:
            return {'mode': REAL_MODE,
                    ROLE_ROUTE: name(self.roles) if self.roles is not None else None,
                    DM_ROUTE: name(self.dm_adapter) if self.dm_adapter is not None else None}
        return {'mode': SCRIPTED_PI_MODE, ROLE_ROUTE: name(self.pi), DM_ROUTE: name(self.pi)}

    def close(self):
        # Serialize cleanup attempts without making retirement wait for a
        # provider call. Provider close hooks run outside _close_lock as well;
        # real transports use them to cancel the active operation.
        with self._cleanup_lock:
            with self._close_lock:
                if not self._retired:
                    self._retired = True
                    self._generation += 1
                if self._closed:
                    return None
                adapters = tuple(adapter for adapter in self._close_pending
                                 if not self._has_admitted_resource_lease_locked(adapter)
                                 and not self._is_deferred_locked(adapter))
                pending = list(self._close_pending)
            cleanup_failures = []
            for adapter in adapters:
                closer = getattr(adapter, 'close', None)
                if closer is None:
                    pending.remove(adapter)
                    continue
                try:
                    closer()
                except BaseException as error:
                    # One route must not prevent the other owned adapters from
                    # releasing their resources. A failed adapter remains the
                    # only pending owner for the next close attempt.
                    cleanup_failures.append(error)
                else:
                    pending.remove(adapter)
            with self._close_lock:
                self._close_pending = tuple(pending)
                if not pending and self._dispatches == 0:
                    self._closed = True
            if not cleanup_failures:
                return None
            primary = cleanup_failures[0]
            for cleanup_error in cleanup_failures[1:]:
                primary.add_note('Cleanup also failed: ' + type(cleanup_error).__name__)
            raise primary


__all__ = ['DM_ROUTE', 'ProviderAdapter', 'ProviderRouter', 'PiProviderAdapter',
           'RealProviderAdapter', 'REAL_MODE', 'ROLE_ROUTE', 'SCRIPTED_PI_MODE']
