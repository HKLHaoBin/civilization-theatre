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