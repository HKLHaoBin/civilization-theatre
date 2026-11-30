"""Focused I5/I3 integration contracts; no product or external services."""
import io
from contextlib import redirect_stdout
from unittest import TestCase
from unittest.mock import patch

from app import product_cli
from app.actor_execution import ExecutionPolicy
from app.coordinator_execution import CoordinatorAttempt, CoordinatorPermit
from app.product_cli import ProductSession
from app.world import WorldError


class _Worker:
    def __init__(self):
        self.joined = []

    def join(self, timeout):
        self.joined.append(timeout)

    def is_alive(self):
        return False


class _Coordinator:
    def __init__(self):
        self.worker = _Worker()
        self.error = None
        self.calls = []

    def run(self):
        self.calls.append("run")

    def resume(self):
        self.calls.append("resume")


class _World:
    def snapshot(self):
        return dict(world_id="compat-world", revision=3, time=0, status="running")


class _Session:
    def __init__(self):
        self.world = _World()
        self.calls = []

    def __enter__(self):
        return self

    def __exit__(self, kind, value, trace):
        return False

    def run(self, timeout):
        self.calls.append(("run", timeout))
        return self.world.snapshot()

    def resume(self, timeout):
        self.calls.append(("resume", timeout))
        return self.world.snapshot()


class Issue5I3CompatibilityTests(TestCase):
    def test_stop_during_heartbeat_backoff_is_clean_shutdown(self):
        entered = __import__("threading").Event()

        class BusyWorld:
            def renew_coordinator_execution(self, permit, *, ttl_seconds):
                entered.set()
                raise WorldError("EXECUTION_STORAGE_BUSY", "synthetic local contention")

        attempt = CoordinatorAttempt(
            BusyWorld(),
            CoordinatorPermit("world-1", "original-token", 1),
            ExecutionPolicy(ttl_seconds=1, renew_interval_seconds=.01, busy_budget_seconds=.5),
        )
        failures = []
        attempt.start(lambda: failures.append(attempt.failure))
        self.assertTrue(entered.wait(2))
        self.assertTrue(attempt.finish())
        self.assertEqual(failures, [])
        self.assertIsNone(attempt.failure)
        self.assertFalse(attempt.thread.is_alive())

    def test_product_session_run_and_resume_remain_public_wrappers(self):
        session = object.__new__(ProductSession)
        session.coordinator = _Coordinator()
        session.world = _World()

        self.assertEqual(session.run(17), session.world.snapshot())
        self.assertEqual(session.resume(19), session.world.snapshot())
        self.assertEqual(session.coordinator.calls, ["run", "resume"])
        self.assertEqual(session.coordinator.worker.joined, [17, 19])

    def test_product_cli_run_and_resume_subcommands_remain_public(self):
        for command, timeout in (("run", 17.5), ("resume", 19.5)):
            with self.subTest(command=command):
                session = _Session()
                output = io.StringIO()
                with patch.object(product_cli, "open_session", return_value=session):
                    with redirect_stdout(output):
                        result = product_cli.main([
                            "--data-dir", "D:/compat-owned-world",
                            command,
                            "--provider", "component-scripted",
                            "--timeout", str(timeout),
                        ])
                self.assertEqual(result, 0)
                self.assertEqual(session.calls, [(command, timeout)])
                self.assertIn('"product_runtime_executed": true', output.getvalue())


if __name__ == "__main__":
    import unittest
    unittest.main()
