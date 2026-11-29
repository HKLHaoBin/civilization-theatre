Issue #2 bounded cold start and world import — contributor stage

Worktree
- Root: D:/Dev/src/civilization-theatre-workers/i2
- Branch: issue/i2
- Base HEAD at entry: d61844164ea34eb42dc5b99c7cb72ef1d97c6b3a
- Issue: https://github.com/HKLHaoBin/civilization-theatre/issues/2
- Stage: i2-fix-r1-20261129

Prerequisites read before editing
- D:/Dev/src/civilization-theatre/handoffs/issue-2-cold-start-world-import.md
- C:/Users/We3q/AppData/Local/hermes/cursor-imports/global-instructions/AGENTS.md
- native/isolation-runtime/README.md
- inherited I1 WORKER-RECEIPT.md

Implemented
- Captured the immutable first-snapshot mutation baseline inside the geography restore boundary before the geography loan is attached; post-operation pathology, economy/projects, P04, and military guards now compare against that baseline and roll back tampering.
- Metered top-level JSON split projections before creating entry tuples, decoded keys, and projected strings; a sub-1 MiB many-member row now reaches the existing 16 MiB live-account refusal/poison path.
- Added strict geography restore decoding while preserving the permissive I1 direct geography-loan primitive; restore rejects duplicate keys, non-finite numbers, and escaped lone surrogates with INVALID_SNAPSHOT.
- Added strict geography source loading before source_digest; duplicate/non-finite/surrogate source records and source_digest lone-CR failures map to SOURCE_DRIFT.
- Cold stored-JSON preflight now maps RecursionError to INVALID_SNAPSHOT; strict lifecycle JSON scanning also rejects escaped lone surrogates.
- Kept P04 projection pricing geography-free when the geography loan is already owned, preserving the live-account boundary across repeated restore/projection calls.
- Added focused I2 regressions for all six review findings, including four frozen-genesis mutation families, top-field ledger refusal, strict source/restore boundaries, recursion conversion, rollback atomicity, live-account poisoning, and four-country cold readback.

Exact validation commands and exits
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_i2_cold_import — exit 0; 11 tests passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_scenario — exit 0; 20 tests passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_world — exit 0; 13 tests passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_disease.DiseaseTests.test_freeze_post_guard_rolls_back_rules_config_time_digest_and_sql — exit 0; 1 test passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_economy_genesis_v1.EconomyGenesisTests.test_F_real_mutate_strict_frozen_fields_and_pathology_rollback — exit 0; 1 test passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_military_v1.MilitaryVerticalTests.test_frozen_rules_and_forged_arrival_or_control_fail_without_world_write — exit 0; 1 test passed.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest app.tests.test_lifecycle_source_drift1103.LifecycleSourceDriftTests.test_geography_hash_priority_plain_domain_and_exception_debt — exit 0; 1 test passed; I1 permissive direct-loan boundary preserved.
- python3 -B -m py_compile app/world.py app/coordinator_scheduler.py app/scenario.py app/tests/test_i2_cold_import.py — exit 0.
- git diff --check — exit 0.
- Direct _LifecycleLiveLedger and focused many-member _lc_split_top_field probes — exit 0; over-cap refusal poisoned the ledger and sibling/renewal/after-poison holds were refused.

Acceptance evidence covered
- Iron-4 opening: revision 1, time 0, four countries, snapshot(1) readback equal to the opening state, and canonical scenario digest.
- Repeated formal iron-4/iron-5/iron-6 openings: explicit people/offices/resources and disjoint world IDs; scenario test exit 0.
- Unicode: Chinese, non-BMP, combining, and escaped-surrogate loader/new-world/strict-restore cases; scenario and I2 tests exit 0.
- Strict source/loader/restore boundaries: duplicate keys, non-finite values, malformed fields, lone surrogates, self-consistent geography hashes, recursion, and no-partial-world checks.
- Rollback: injected mutation exception left the SQLite file bytes and snapshot unchanged.
- Live-account: under-cap admission, over-cap refusal, poison latch, no sibling admission, and no renewal.
- Original full-geography saves remain readable and first post-restore mutation writes a geography-free dynamic snapshot; world test exit 0.

Unverified layers and blockers
- Native AppContainer/LPAC, trusted-path, Job, shutdown, cleanup, and same-identity SQLite acceptance were not rerun by I2; the merged I1 README/receipt was consumed as the integration boundary, but no merged I1 launcher API/generation-manifest seam is available in this worktree.
- Full product/server/CLI acceptance, generation-manifest-bound source attestation, CI, browser, device, VM, release, and publication acceptance were not run or claimed.
- The full parent1043 host-layer event-wakeup regression and the parent1128 lifecycle full-restore method were attempted but remain outside this bounded I2 pass: the former hit the inherited host/preflight live-account or WINDOW_RECOVERY_UNPROVEN path, and the latter hit the inherited short EntryBudget/EXECUTION_STORAGE_BUSY path during lifecycle setup. Focused I2 P04/frozen and I1 direct-geography tests passed.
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
- Commit: 1f926c28648a40c972e9109fbac4e69353e8d5ce
- Remote branch: origin/issue/i2 at 1f926c28648a40c972e9109fbac4e69353e8d5ce
- PR: https://github.com/HKLHaoBin/civilization-theatre/pull/16
- PR state at readback: OPEN; headRefName issue/i2; baseRefName main; headRefOid 1f926c28648a40c972e9109fbac4e69353e8d5ce
- PR update comment: https://github.com/HKLHaoBin/civilization-theatre/pull/16#issuecomment-7261465964
- Issue #2 remains OPEN; PR #13 was already merged as unrelated I3 history and was not rewritten.
- Completion relay JSON: D:/Dev/src/civilization-theatre-workers/i2/.worker-stage-i2-fix-r1.json
