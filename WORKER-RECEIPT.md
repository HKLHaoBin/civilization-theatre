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

Issue #2 bounded cold start and world import — constrained I2 fix/re-review stage

Worktree
- Root: D:/Dev/src/civilization-theatre-workers/i2
- Branch: issue/i2
- Issue: https://github.com/HKLHaoBin/civilization-theatre/issues/2
- PR: https://github.com/HKLHaoBin/civilization-theatre/pull/16
- Stage: i2-fix-r2-20261129
- Child session: local-f5d9ebd8fda8365741dfd59525ec343d6ded21fd7bc3a525a581c2c4324d6779
- Required integrated base: d982ac578113fc9bb74dbdd6422db5831068d5a2
- Review candidate named by prompt: 2ecad81af41fc17c41c1dac51048df88ebbf3229
- Actual worktree head observed before this pass: cd939f940a9181b2d8d6c2f40bd8d200072a56a1

Integrated compatibility
- Integrated d982ac578113fc9bb74dbdd6422db5831068d5a2 before the fix pass.
- Preserved the I3 actor/coordinator heartbeat retry, post-backoff stop/deadline handling, original-permit identity, ProductSession.run()/resume(), product CLI run/resume, server run/resume, and app/tests/test_issue3_heartbeat_reopen.py.

Implemented
- Captured the immutable first-snapshot baseline before geography restoration in WorldStore mutation, scheduler window opening, and technical window effect paths; frozen pathology, economy/projects, P04, and military guards now compare against immutable genesis material.
- Strictly decoded source geography and persisted geography at their boundaries. Duplicate keys, non-finite values, malformed JSON, lone-CR/Unicode source failures, escaped surrogates, and invalid persisted strings now map to stable SOURCE_DRIFT or INVALID_SNAPSHOT domains without leaking raw JSON/Unicode exceptions.
- Rejected duplicate geography members on the strict restore path while preserving the permissive direct I1 geography-loan primitive required for compatibility.
- Made top-level stored-state splitting use a scalar-only preflight and ledger admission before entry/key/tuple/projection construction; removed the unmetered bracket-stack and match-list path while preserving the 16 MiB poison/refusal behavior.
- Converted deep stored JSON and cold validator RecursionError paths to WorldError('INVALID_SNAPSHOT', ...).
- Preserved legacy full-geography saves and geography-free dynamic snapshots.
- Added focused I2 regressions for legacy embedded-geography baselines, malformed source/restore JSON, validator recursion, and existing rollback/live-account/strict-boundary cases.

Verified local validation
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_i2_cold_import — exit 0; 13 tests passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_scenario — exit 0; 20 tests passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_world — exit 0; 13 tests passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_issue3_heartbeat_reopen — exit 0; 4 tests passed.
- Focused actor/coordinator heartbeat selectors — exit 0; 4 tests passed.
- Focused server continuous run/step selectors — exit 0; 2 tests passed.
- ProductSession/Coordinator run/resume contract probe — exit 0.
- python3 -B -m py_compile app/world.py app/coordinator_scheduler.py app/coordinator_maintenance.py app/scenario.py app/actor_execution.py app/coordinator_execution.py app/product_cli.py app/server.py app/tests/test_i2_cold_import.py app/tests/test_issue3_heartbeat_reopen.py — exit 0.
- git diff --check — exit 0.

Scope and safety
- No credentials, paid/live/model/browser/device/database service, CI, or destructive external operation was used for validation.
- No merge or self-review was performed; independent review remains not-started.
- Native I1 launcher, AppContainer/LPAC, trusted-path, Job, shutdown, cleanup, same-identity SQLite, generation-manifest, full product/provider, CI, device, VM, release, and publication layers remain unverified and unclaimed.
- Existing untracked prompt, stage-log, diagnostic, cache, build, and relay files were preserved and are not intended for commit.

External delivery
- Requested PR: https://github.com/HKLHaoBin/civilization-theatre/pull/16
- Final source/receipt commit and exact remote head are recorded only after the authorized push/readback; no unverified SHA is written here.

Recovery continuation: i2-fix-r2-recovery-20261129

- Replacement Worker session: local-b25aa703a1e00579a02653168ccdd61a1ab40e64a6576becaf0294b3ba736292.
- Preserved the already delivered I2/I3 source and the prior i2-fix-r2 relay file; no reset, clean, discard, stash, or history rewrite was used.
- Independently revalidated the current candidate after delivery: `app.tests.test_i2_cold_import` 13/13, `app.tests.test_issue3_heartbeat_reopen` 4/4, `app.tests.test_scenario` 20/20, and `app.tests.test_world` 13/13 passed.
- Revalidated py_compile for the changed source/tests and `git diff --check`; both exited 0.
- Independent review remains not-started; no merge or self-review was performed.
- Recovery delivery head and PR readback are written only after the recovery receipt commit is pushed and the remote is queried again.

R3 constrained fix continuation: i2-fix-r3-20261129

- Fixed `_lc_split_top_field()` live-ledger ownership: successful returned
  slices, extracted field strings, decoded key/entry material, result tuples,
  and their carriers stay paid after return. The trusted cold callers release
  each group only after its aliases are gone; exceptional debt remains
  poisoned and unreleasable.
- Added the near-1 MiB live-material regression. It verifies refusal above
  the 16 MiB ledger limit, retained debt, and stable post-poison refusal.
- Restored `test_frozen_p071_database_is_not_migrated_or_given_scenario_identity`
  as an in-tree v1-shaped compatibility regression. It asserts exact legacy
  readback, no scenario identity migration, immutable bytes, same-pack
  readback, and explicit scenario mismatch refusal.
- Source/test commit pushed: `e4b0af9931a07aa20d2ef11440fd4ca517093528`.
- Remote `issue/i2` read back at that exact source/test head before this receipt update.
- PR #16 remains OPEN: https://github.com/HKLHaoBin/civilization-theatre/pull/16

R3 local validation

- `app.tests.test_i2_cold_import` — 14 tests passed.
- `app.tests.test_scenario` — 21 tests passed.
- `app.tests.test_world` — 13 tests passed.
- `app.tests.test_issue3_heartbeat_reopen` — 4 tests passed.
- Focused server bounded-step and continuous-horizon selectors — 2 tests passed.
- `py_compile` for the changed source/test set and preserved I2/I3 modules —
  exit 0.
- `git diff --check` — exit 0.
- Product-pack route tests were attempted but blocked before test execution by
  the absent in-tree `generation-manifest.json`; no manifest was fabricated.
- No independent review, merge, CI, product generation, live/paid/network/
  model/browser/device operation, or external database service was used.

R4 constrained fix continuation: i2-fix-r4-20261129

- Fixed `_lc_split_top_field()` so both lexical passes reject a trailing comma
  before the top-level `}`, including a final `_geography` field. Persisted
  snapshot decoding now keeps the stable `INVALID_SNAPSHOT` domain on the live
  restore path instead of exposing JSON decoder errors.
- Added the actor heartbeat stop sentinel at the retry check boundary. A stop
  arriving on the final busy retry now exits cleanly without recording a
  heartbeat failure or redispatching; the existing deadline guard remains
  covered.
- Fixed `_LifecycleJSONScan.string()` to reject ordinary text after a pending
  high surrogate. Persisted embedded geography now reports `INVALID_SNAPSHOT`.
- `app.tests.test_i2_cold_import` — 16 tests passed.
- `app.tests.test_issue3_heartbeat_reopen` — 5 tests passed.
- `app.tests.test_scenario` — 21 tests passed.
- `app.tests.test_world` — 13 tests passed.
- `py_compile` for the changed source/tests — exit 0.
- `git diff --check` — exit 0.
- A combined scenario/world/I2/I3 unittest invocation ran 55 tests but exited
  with two `EXECUTION_STORAGE_BUSY` errors in world initialization; the same
  scenario and world suites passed when rerun separately, and the I2/I3 suites
  passed in their focused invocation. No result from the failed combined run
  is counted as a pass.
- No independent review, merge, CI, product generation, live/paid/network/
  model/browser/device operation, or external database service was used.
- Source/test/receipt commit and exact remote head are recorded only after the
  authorized push and PR readback; no unverified SHA is written here.

R5 constrained fix continuation: i2-fix-r5-20261129

- Restored the complete historical I3 section above without deleting its prior validation, blocker, head, or PR delivery evidence.
- Wrapped malformed UTF-8 persisted snapshot text at the `_lc_root_row()` boundary; cold restore and live mutation now expose stable `WorldError('INVALID_SNAPSHOT', ...)` instead of raw sqlite3.OperationalError.
- Added persisted snapshot-root structure validation before frozen and explicit-scenario checks. `{}`, `[]`, `null`, scalar roots, and incomplete root objects now return `INVALID_SNAPSHOT`.
- Fenced actor heartbeat stop through the final busy re-raise and maintenance failure recording. An `Attempt.finish()` stop racing after the heartbeat check now exits cleanly without recording `EXECUTION_STORAGE_BUSY` as actor failure.
- `app.tests.test_i2_cold_import` — 18 tests passed.
- `app.tests.test_issue3_heartbeat_reopen` — 7 tests passed.
- `app.tests.test_scenario` — 21 tests passed.
- `app.tests.test_world` — 13 tests passed.
- Focused server bounded-step and continuous-horizon selectors — 2 tests passed.
- Focused actor/coordinator heartbeat selectors — 4 tests passed.
- `python3 -B -m py_compile app/world.py app/actor_execution.py app/tests/test_i2_cold_import.py app/tests/test_issue3_heartbeat_reopen.py` — exit 0.
- `git diff --check` — exit 0.
- No credentials, paid/live/model/browser/device/database service, CI, merge, or self-review was used; review status remains not-started.
- Source/test/receipt commit and exact remote head are recorded only after the authorized push and PR readback; no unverified SHA is written here.

R6 constrained fix continuation: i2-fix-r6-20261129

- Preserved the existing `issue/i2` worktree and all prior I2/I3 source, tests,
  receipt history, and untracked relay artifacts.
- Extended the strict persisted-geography restore boundary through the
  `_lc_geo_query(...).fetchone()` for `world_constants.value` and `sha256`.
  Non-busy malformed UTF-8 fetch failures now become stable
  `WorldError('INVALID_SNAPSHOT', ...)` in both cold and live restore; an
  authoritative SQLite busy/locked code remains `EXECUTION_STORAGE_BUSY`.
- Removed exception-text matching for `locked`/`busy` from snapshot-row
  classification. `_lc_root_row()` now uses only the SQLite error code/base
  code, so malformed snapshot text containing `busy` remains
  `INVALID_SNAPSHOT` and cannot enter the storage-busy retry domain.
- Added focused regressions for malformed UTF-8 in persisted geography value
  and digest fields across cold/live restore, plus malformed snapshot text
  containing `busy` across cold/live restore.

R6 local validation

- `app.tests.test_i2_cold_import` — 20 tests passed.
- `app.tests.test_issue3_heartbeat_reopen` — 7 tests passed.
- `app.tests.test_scenario` — 21 tests passed.
- `app.tests.test_world` — 13 tests passed.
- Focused actor/coordinator heartbeat and server bounded-run selectors — 6
  tests passed.
- `python3 -B -m py_compile` for the changed source/test set and preserved
  I2/I3 modules — exit 0.
- `git diff --check` — exit 0.
- No independent review or self-review, merge, CI, product generation, live/
  paid/model/browser/device operation, or external service/database call was
  used for validation.

R6 external delivery

- Source/test/receipt commit and exact remote `issue/i2` head are recorded only
  after the authorized push and PR readback; no unverified SHA is written here.
- PR #16 remains open at https://github.com/HKLHaoBin/civilization-theatre/pull/16
- Review status: not-started; no merge or self-review was performed.

R7 constrained fix continuation: i2-fix-r7-20261129

- Preserved the existing `issue/i2` worktree, required integrated base,
  prior I2/I3 source and tests, complete receipt history, and untracked relay
  artifacts.
- Fixed only the direct no-owner geography restore boundary: the strict
  classification now covers `db.execute(...).fetchone()` for
  `world_constants.value` and `sha256`.
- Malformed UTF-8 fetch failures now map to stable
  `WorldError('INVALID_SNAPSHOT', ...)`; fetch-time SQLite busy/locked
  classification uses the authoritative SQLite error code/base code and does
  not inspect exception text.
- Added a focused `Adjudicator.preview` direct-restore regression covering
  malformed UTF-8 in both persisted geography fields.

R7 local validation

- `app.tests.test_i2_cold_import.I2ColdImportTests.test_adjudicator_preview_direct_restore_classifies_malformed_geography_fetch` — 1 test passed.
- `app.tests.test_i2_cold_import` — 21 tests passed.
- `app.tests.test_scenario` — 21 tests passed.
- `app.tests.test_world` — 13 tests passed.
- `app.tests.test_issue3_heartbeat_reopen` — 7 tests passed.
- `python3 -B -m py_compile` for the changed source/test set and preserved
  I2/I3 modules — exit 0.
- `git diff --check` — exit 0.
- No credentials, paid/live/model/browser/device operation, external database
  service, CI, merge, or self-review was used for validation; review remains
  not-started.

R7 external delivery

- Source/test/receipt commit pushed: `1c4b221e9b82320e4e6428d04375aea3cd1468f9`.
- Remote `issue/i2` read back at that exact head after the authorized push.
- PR #16 remains OPEN at https://github.com/HKLHaoBin/civilization-theatre/pull/16
  with required base `d982ac578113fc9bb74dbdd6422db5831068d5a2`.
- A receipt-only follow-up is required to carry this post-push readback into
  the committed audit history; its final remote head is written to the relay
  JSON only after that push and readback.

R8 constrained fix continuation: i2-fix-r8-20261129

- Preserved the existing `issue/i2` worktree, required integrated base,
  prior I2/I3 source and tests, complete receipt history, and untracked relay
  artifacts.
- Fixed only `_lc_validate_snapshot_root`: legacy v1/P071 roots may omit
  `pathology_sha256` and use `pathology_frozen_at=False` without schema refusal.
- Kept `_check_frozen_pathology` as the identity authority, so a later
  snapshot that tampers with the first snapshot's pathology marker or digest
  remains `FROZEN_PATHOLOGY`, not `INVALID_SNAPSHOT`.
- Added focused I2 cold-restore and first-snapshot tampering regressions, and
  updated the existing P07.1 disease legacy case to use the historical false
  marker.

R8 local validation

- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_i2_cold_import` — exit 0; 23 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_issue3_heartbeat_reopen` — exit 0; 7 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_scenario` — exit 0; 21 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_disease` — exit 0; 14 tests passed.
- `python3 -B -m py_compile app/world.py app/actor_execution.py app/coordinator_maintenance.py app/coordinator_scheduler.py app/scenario.py app/tests/test_i2_cold_import.py app/tests/test_disease.py app/tests/test_issue3_heartbeat_reopen.py app/tests/test_scenario.py` — exit 0.
- `git diff --check` — exit 0.
- No credentials, paid/live/model/browser/device operation, external database
  service, CI, merge, or self-review was used for validation; review remains
  not-started.

R8 external delivery

- Source/test commit pushed: `dccaac7ff2d8ad189cf4a6a3eb6f24909019b04b`.
- Remote `issue/i2` read back at that exact head after the authorized push.
- PR #16 remains OPEN at https://github.com/HKLHaoBin/civilization-theatre/pull/16
  with required base `d982ac578113fc9bb74dbdd6422db5831068d5a2`.
- Verified R8 PR update comment:
  https://github.com/HKLHaoBin/civilization-theatre/pull/16#issuecomment-7269069368
- This receipt-only follow-up carries the post-push readback into the audit
  history; its final remote head is written to the relay JSON only after the
  follow-up push and readback.
- Review status: not-started; no merge or self-review was performed.