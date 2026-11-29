Issue #3 contributor implementation receipt — I3 heartbeat renewal and 90-day reopen

Worktree
- Root: D:/Dev/src/civilization-theatre-workers/i3
- Branch: issue/i3
- Base/head at entry: d61844164ea34eb42dc5b99c7cb72ef1d97c6b3a
- Issue: https://github.com/HKLHaoBin/civilization-theatre/issues/3
- Stage: i3-implementation-r1-20261129
- Child session: local-abb72bd06b4c552a2b71c912de51636c2554954186bd44491a17f4945b3d5333

I1 boundary consumed
- The merged I1 boundary remains the Rust Windows AppContainer/Job launcher and JSON receipt in native/isolation-runtime.
- No Python thread/token isolation replacement was added.
- No native runtime source was changed in this stage; I1's native validation remains the inherited d618441 candidate evidence.

Implemented
- Heartbeat storage_retry now has an opt-in heartbeat-only post-backoff guard callback.
- Actor heartbeat renewal rechecks the original Attempt after each retry backoff, preserving the original permit and deadline and preventing a late redispatch.
- Coordinator heartbeat renewal uses the same original permit, preserves the first failure, handles stop during retry backoff without converting normal shutdown into a failure, and joins its maintenance thread.
- Coordinator exposes named run/resume entry points over the existing start(continuous=True) path.
- ProductSession exposes step/run/resume through the same Coordinator/world/actor owner path; default step behavior is preserved.
- Product CLI adds explicit run and resume commands without changing init/read/step/serve defaults.
- Server /api/control run/resume routes through the named Coordinator methods.
- Added focused local tests for early retry success, original-permit identity, post-backoff deadline/no-redispatch, clean stop/join, exact 90-day horizon pause, same-world cold reopen, and continuation beyond the horizon.

Intended files
- app/actor_execution.py
- app/coordinator_execution.py
- app/product_cli.py
- app/server.py
- app/tests/test_issue3_heartbeat_reopen.py
- WORKER-RECEIPT.md

Inherited/unrelated files preserved and not staged by design
- WORKER-PROMPT-R1.md
- WORKER-STAGE-i3-r1.log

Validation commands and exits
- python3 -m py_compile app/actor_execution.py app/coordinator_execution.py app/product_cli.py app/server.py app/tests/test_issue3_heartbeat_reopen.py — exit 0
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m unittest -v app.tests.test_issue3_heartbeat_reopen — exit 0; 4 tests passed
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m unittest -v app.tests.test_issue3_heartbeat_reopen app.tests.test_server.ServerTests.test_continuous_run_stops_at_horizon app.tests.test_server.ServerTests.test_step_runs_a_bounded_actor_window_then_pauses — exit 0; 6 tests passed
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m unittest -v app.tests.test_actor_execution.ActorExecutionTests.test_heartbeat_renews_real_lease_while_request_holds_pipeline_lock app.tests.test_actor_execution.ActorExecutionTests.test_renew_busy_retries_original_permit_without_new_acquisition app.tests.test_actor_failure_scope.ActorFailureScopeTests.test_private_retry_backoff_rechecks_original_attempt_before_busy_exit app.tests.test_coordinator_parent_acceptance.ParentAcceptance.test_root_maintenance_independent_of_pipeline_lock_and_readonly_host — exit 0; 4 tests passed
- git diff --check — exit 0
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m unittest -v app.tests.test_actor_execution app.tests.test_actor_failure_scope app.tests.test_coordinator_execution app.tests.test_server — exit 1; 68 tests executed, 18 errors. The failing layers are existing modern lifecycle/material-budget paths and provider/product setup paths, not the focused I3 selectors.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m unittest -v app.tests.test_product_entry950 — exit 1; ProductSession tests are blocked before execution because generation-manifest.json is absent from this I1-base worktree.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m unittest -v app.tests.test_production_loop_v1.ProductionLoopTests.test_B_real_ninety_day_hold_resume_once app.tests.test_coordinator_windows.CoordinatorWindowTests.test_new_worldstore_and_deferred_host_can_recover_only_original_private_file app.tests.test_coordinator_windows.CoordinatorWindowTests.test_next_is_readonly_and_returns_first_pending_without_claim app.tests.test_coordinator_windows.CoordinatorWindowTests.test_complete_requires_every_terminal_private_closed_and_preserves_queue — exit 1; 2 focused scheduler/90-day cases hit the existing _LifecycleLiveLimit 16 MiB material boundary, while the cold-reopen and read-only-window cases passed.

Unverified layers and blockers
- No independent review/self-review was performed; review status remains not-started.
- No CI, merge, device, browser, VM, release, native rebuild, paid call, model call, live service, network service, credential, or destructive external operation was used for acceptance.
- The actual ProductSession generation path could not be exercised because generation-manifest.json is not present at the repository root.
- The modern schema-3 lifecycle/production and fully registered 90-day scheduler chain remain blocked by the inherited 16 MiB lifecycle material boundary in this I1-base worktree.
- I2/I5/I6 soft seams are absent at this base. The focused I3 extension does not duplicate those authorities; integrated lifecycle/material acceptance remains a follow-up for the owning stages.
- Existing provider/Node-backed product tests were not treated as model or product acceptance; one parent path reports PI_WORKER_EXITED and remains unverified.
- The I1 native launcher/receipt was consumed as an inherited boundary; no new native Windows execution evidence was produced here.

External delivery
- The requested PR #14 did not exist in the repository when checked; the pushed branch created PR #13 instead.
- PR status: verified open at https://github.com/HKLHaoBin/civilization-theatre/pull/13.
- Verified PR head before this receipt-only follow-up: 5c9e60731aaa3a73e88c8871a1e4f9f0c35533b7.
- The PR is linked to Issue #3 in its body. No merge or self-review was performed.
