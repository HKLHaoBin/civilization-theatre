Issue #2 bounded cold start and world import — contributor stage

Worktree
- Root: D:/Dev/src/civilization-theatre-workers/i2
- Branch: issue/i2
- Base HEAD at entry: d61844164ea34eb42dc5b99c7cb72ef1d97c6b3a
- Issue: https://github.com/HKLHaoBin/civilization-theatre/issues/2
- Stage: i2-implementation-r1-20261129

Prerequisites read before editing
- D:/Dev/src/civilization-theatre/handoffs/issue-2-cold-start-world-import.md
- C:/Users/We3q/AppData/Local/hermes/cursor-imports/global-instructions/AGENTS.md
- native/isolation-runtime/README.md
- inherited I1 WORKER-RECEIPT.md

Implemented
- Canonical-LF source-byte hashing for Windows CRLF/LF geography identity, with unsupported lone carriage-return rejection.
- Strict scenario identity validation across country, place, office, person, and person-name namespaces; local person locations remain bounded to the owning country's places.
- Cold restore reuses the first immutable decoded state instead of reparsing the same snapshot; legacy full-geography snapshots are split without materializing the large geography value during top-level scanning.
- Cold stored-JSON validation now rejects duplicate keys, non-finite constants, invalid builtin shapes, and escaped lone surrogates with INVALID_SNAPSHOT.
- Cold/world JSON allocation paths preserve the existing 16 MiB live-account and 1 MiB row boundaries while avoiding duplicate graph scratch for already-accounted projections.
- Mutation root prepayment excludes the separately paid static geography graph; legacy restore avoids reparsing full geography for frozen-baseline checks.
- Added focused I2 tests for source canonicalization, namespace collision, duplicate loader/restore keys, rollback atomicity, live-account poisoning/no sibling admission/no renewal, and four-country cold readback.

Exact validation commands and exits
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_i2_cold_import — exit 0; 6 tests passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_scenario — exit 0; 20 tests passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_world — exit 0; 13 tests passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_world.WorldTests.test_13_original_full_geography_saves_remain_readable — exit 0.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_world.WorldTests.test_03_ninety_days_food_conservation_and_extension — exit 0.
- python3 -B AST parse check for app/world.py, app/coordinator_scheduler.py, app/scenario.py, app/tests/test_scenario.py, and app/tests/test_i2_cold_import.py — exit 0.
- git diff --check — exit 0.
- Direct _LifecycleLiveLedger under-cap/over-cap poison probe — exit 0; over-cap refusal poisoned the ledger and sibling/renewal holds were refused.

Acceptance evidence covered
- Iron-4 opening: revision 1, time 0, four countries, snapshot(1) readback equal to the opening state, and canonical scenario digest.
- Repeated formal iron-4/iron-5/iron-6 openings: explicit people/offices/resources and disjoint world IDs; scenario test exit 0.
- Unicode: Chinese, non-BMP, combining, and escaped-surrogate loader/new-world/explicit-restore cases; scenario test exit 0.
- Strict loader/restore boundaries: duplicate keys, non-finite values, malformed fields, lone surrogates, and no-partial-world checks.
- Rollback: injected mutation exception left the SQLite file bytes and snapshot unchanged.
- Live-account: under-cap admission, over-cap refusal, poison latch, no sibling admission, and no renewal.
- Original full-geography saves remain readable and first post-restore mutation writes a geography-free dynamic snapshot; world test exit 0.

Unverified layers and blockers
- Native AppContainer/LPAC, trusted-path, Job, shutdown, cleanup, and same-identity SQLite acceptance were not rerun by I2; the merged I1 README/receipt was consumed as the integration boundary, but no merged I1 launcher API/generation-manifest seam is available in this worktree.
- Full product/server/CLI acceptance, generation-manifest-bound source attestation, CI, browser, device, VM, release, and publication acceptance were not run or claimed.
- app.tests.test_lifecycle_rollback1152 was attempted and exited 1 because the inherited generation-manifest.json is absent; no I2 claim depends on that blocked layer.
- No credentials, live/paid/model/network/browser/device/database services, destructive external changes, or native ACL/process changes were used.
- PR #13 is already merged as the unrelated I3 PR; I2 delivery uses a new PR linked to Issue #2 rather than rewriting merged history.

Intended files
- app/coordinator_scheduler.py
- app/scenario.py
- app/world.py
- app/tests/test_scenario.py
- app/tests/test_i2_cold_import.py
- WORKER-RECEIPT.md

Not staged by design
- WORKER-PROMPT-R1.md
- WORKER-STAGE-i2-r1.log
- any inherited diagnostic, cache, build, or credential files

Review status
- Independent review: not started.
- No merge or self-review performed.

External delivery
- Commit: 45530ac3f5794c371cc831613c58b1ea20b89c42
- Remote branch: origin/issue/i2 at 45530ac3f5794c371cc831613c58b1ea20b89c42
- PR: https://github.com/HKLHaoBin/civilization-theatre/pull/16
- PR state at readback: OPEN; headRefName issue/i2; baseRefName main; headRefOid 45530ac3f5794c371cc831613c58b1ea20b89c42
- Issue #2 remains OPEN; PR #13 was already merged as unrelated I3 history and was not rewritten.
- Completion relay JSON: D:/Dev/src/civilization-theatre-workers/i2/.worker-stage-i2-r1.json
