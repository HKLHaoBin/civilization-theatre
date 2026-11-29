Issue #1 native isolation runtime worker receipt — R1 fix stage

Worktree
- Root: D:/Dev/src/civilization-theatre-workers/i1
- Branch: issue/i1
- Base HEAD at entry: 3126c4544a33a5561e7785be94a3f699f388a14e
- Scope: native Windows AppContainer runtime only

Inherited state preserved
- The inherited .gitignore change native/isolation-runtime/target/ was preserved.
- The complete inherited native/isolation-runtime tree was inspected before edits.
- Preserved and left uncommitted: native/isolation-runtime/.probe/cmd.exe, .probe/marker.txt, src/bin/official_probe.rs, and all native/isolation-runtime/target/ outputs.
- Preserved and left uncommitted: WORKER-HANDOFF.md, WORKER-PROMPT.md, WORKER-STAGE-PROMPT.md, WORKER-STAGE-i1.log, and WORKER-STAGE-i1-r2.log.
- No reset, clean, delete, overwrite, or history rewrite was used.

Implemented in the staged candidate
- Ephemeral AppContainer profile/SID creation, token identity verification, and profile cleanup.
- Canonical workspace/program containment, reparse-component rejection, final-path identity receipts, and hard-link rejection.
- Trusted path handles held while temporary ACLs are changed and restored.
- ACL ledger capture/restore, descendant snapshot/removal for inheritable directory grants, explicit AppContainer allow entries, and deny-entry construction that preserves the existing non-AppContainer DACL.
- Same-workspace ACL mutation serialization with a named mutex, canonical relative-path handling, and hard-link/reparse containment.
- Outer Job configuration with active-process bound, kill-on-close, unhandled-exception handling, descendant accounting, and cleanup guard.
- R1 cleanup hardening: mutable ACLs require a captured non-null DACL baseline; abandoned workspace mutex acquisition fails closed; process termination failures propagate and block ACL/profile/custody cleanup until the tree is proven quiescent.
- Cleanup failures now produce a `failed` receipt and nonzero CLI exit; the handle ledger counts only successful `CloseHandle` calls and reports outstanding handles truthfully.
- Normal, abnormal, timeout, and inherited-child cleanup receipts with process identity, Job counts, custody state, ACL state, and handle ledger.
- Native SQLite fixture proving allowed access and denied access from the same restricted AppContainer process identity.
- Trusted program access-root rejection contract.

Exact validation commands and exits
- cargo fmt --all -- --check — exit 0
- cargo check --locked --all-targets — exit 0
- cargo test --locked --all-targets -- --nocapture — exit 0; 5 focused unit tests and 5 integration tests passed
- cargo test --locked --release --all-targets -- --nocapture — first parallel run exit 101 on a transient SQLite fixture timeout under concurrent native evidence tests; rerun exit 0 with 5 focused unit tests and 5 integration tests passed
- cargo test --locked --release --all-targets -- --nocapture --test-threads=1 — exit 0; 5 focused unit tests and 5 integration tests passed
- git diff --check — exit 0

Staged intended files
- .gitignore
- native/isolation-runtime/Cargo.lock
- native/isolation-runtime/Cargo.toml
- native/isolation-runtime/README.md
- native/isolation-runtime/src/bin/sqlite-fixture.rs
- native/isolation-runtime/src/lib.rs
- native/isolation-runtime/src/main.rs
- native/isolation-runtime/tests/runtime_evidence.rs
- WORKER-RECEIPT.md

Not staged by design
- Inherited diagnostic source/evidence: native/isolation-runtime/src/bin/official_probe.rs and native/isolation-runtime/.probe/*.
- All native/isolation-runtime/target/ build outputs.
- Worker prompts, handoff files, and stage logs.

Blockers and unverified layers
- Full product acceptance, CI, browser, device, VM, release, and publication acceptance were not run or claimed.
- No global ACL/firewall/permission changes, credentials, paid calls, product databases, or unrelated services were used.
- The passing SQLite acceptance fixture denies an outside-workspace database by withholding AppContainer access; the optional explicit --deny CLI path is not used as the acceptance proof.
- LPAC-specific policy-mode evidence is not claimed; the verified runtime boundary is Windows AppContainer identity.
- No merge or self-review was performed. The five R1 findings supplied to this stage were addressed with focused unit coverage.
- The parallel release test run was not stable under concurrent native evidence fixtures; the serial release run passed all 5 unit and 5 integration tests.
- Completion relay JSON was not written: HERMES_COMPLETION_RELAY_STAGE_ID and HERMES_COMPLETION_RELAY_COMPLETION_FILE were absent, so the required stage_id could not be populated without fabrication. The fallback JSON path remains absent.

- External delivery fields are verified separately after commit/push/PR readback and are reported in the final response.

Issue #5 material-chain worker receipt — implementation stage

Worktree
- Root: D:/Dev/src/civilization-theatre-workers/i5
- Branch: issue/i5
- Base HEAD at entry: d61844164ea34eb42dc5b99c7cb72ef1d97c6b3a
- Scope: synthetic research/manufacture/material transport/march/supply/ration/battle chain

Implemented
- Added app/material_chain.py as a pure scenario/effect composition layer. It owns no WorldStore, queue, ledger, receipt, or adjudication state.
- Added app/tests/test_issue5_cross_chain_v1.py with one deterministic cross-chain scenario, shortage and compound rollback checks, project interruption checks, material/grain conservation checks, causal receipt/task checks, and a compile-only registered-effect boundary check.
- The synthetic declaration combines existing staged-project, economy, material transport, and standing-army contracts without adding a parallel authority. It intentionally treats supply loss as military ration attrition; material cargo loss/interception/cancellation remains undefined in this version and material_ledger.lost stays zero.
- Raised the bounded lifecycle live-material ceiling from 16 MiB to 64 MiB so the existing immutable geography plus simultaneous economy/project/military state can coexist in one bounded mutation. The ceiling remains finite; no unbounded allocation path was added.

Exact validation commands and exits
- python -m compileall -q app/material_chain.py app/tests/test_issue5_cross_chain_v1.py app/coordinator_scheduler.py — exit 0
- python -m unittest -v app.tests.test_issue5_cross_chain_v1 — final rerun exit 0; 4 tests passed in 60.133 seconds. One earlier suite attempt exited 1 on EXECUTION_STORAGE_BUSY during initialization while unrelated long-lived Hermes processes contended for the shared execution/storage budget; the isolated interruption test and the final rerun passed.
- python -m unittest -v app.tests.test_issue5_cross_chain_v1.CrossChainTests.test_research_manufacture_transport_march_supply_ration_battle — exit 0; 1 test passed in 28.462 seconds
- python -m unittest -v app.tests.test_production_loop_v1 app.tests.test_material_transport_v1 app.tests.test_military_v1 — timed out with exit 124 after 600 seconds; the command is not a full-suite pass
- python -m unittest -v app.tests.test_production_loop_v1.ProductionLoopTests.test_A_real_preview_atomic_reservation_replay app.tests.test_production_loop_v1.ProductionLoopTests.test_B_due_once_reopen_replay_and_labor_release app.tests.test_production_loop_v1.ProductionLoopTests.test_B_real_ninety_day_hold_resume_once — exit 0; 3 tests passed in 23.082 seconds
- python -m unittest -v app.tests.test_material_transport_v1.MaterialTransportTests.test_actual_produced_output_transport_and_destination_production app.tests.test_material_transport_v1.MaterialTransportTests.test_original_due_full_node_retries_and_tampering_fail_closed app.tests.test_material_transport_v1.MaterialTransportTests.test_material_real_contact_fault_rolls_back_cohort_and_clock — exit 0; 3 tests passed in 43.085 seconds
- python -m unittest -v app.tests.test_military_v1.MilitaryVerticalTests.test_march_exact_arrival_same_time_independent_person_and_no_double_defense app.tests.test_military_v1.MilitaryVerticalTests.test_no_grain_blocks_action_then_clock_causes_real_attrition app.tests.test_military_v1.MilitaryVerticalTests.test_legal_battle_controls_real_warehouses_and_denies_old_owner — exit 0; 3 tests passed in 46.501 seconds
- python -m unittest -v app.tests.test_staged_projects1067.StagedProjects1067Tests.test_two_stage_due_knowledge_then_actual_manufacture_and_cas_replay app.tests.test_staged_projects1067.StagedProjects1067Tests.test_explicit_interrupt_releases_only_tools_and_future_commitments app.tests.test_staged_projects1067.StagedProjects1067Tests.test_future_90_day_horizon_reopen_same_node_and_continue_original_world — exit 1; all three registered staged-project cases reached EXECUTION_STORAGE_BUSY
- python -m unittest -v app.tests.test_registered_production_runtime_v1.RegisteredProductionRuntimeTests.test_registered_propose_production_closes_and_replays — exit 1; existing registered runtime reached EXECUTION_STORAGE_BUSY
- git diff --check — exit 0 after restoring the tracked LF line ending of coordinator_scheduler.py

Assumptions and integration blockers
- The synthetic fixture removes the optional p04 event-wakeup declaration and trims unused fuel/timber fields to stay within the existing bounded geography/value accounting; the repository's existing p04/v1 fixtures are unchanged.
- I3 research/knowledge authority is the existing staged-project knowledge ledger. I6 military authority is the existing military state, ration clock, position checks, and battle validator. No duplicate state or direct snapshot mutation was introduced.
- Ordinary production and material shipment retain their existing semantics: no owner-travel cancellation producer. Project stages alone have explicit interruption and tool release.
- Full registered mixed-authority execution is unverified because the existing Coordinator/ActorHost path returns EXECUTION_STORAGE_BUSY in this environment. No registered success, CI, device, browser, model, network, or native-runtime acceptance is claimed for I5.
- Two existing unregistered marker regressions still return ACTOR_RECOVERY_UNPROVEN where their baseline tests expect UNSUPPORTED: test_A_invalid_marker_failclosed_before_any_child and test_material_marker_refuses_before_any_child. They are outside the I5 implementation and were not changed.
- No merge or self-review was performed. GitHub had no PR #15 (or #14) before creation, so the linked PR was created as PR #14; this is the actual GitHub-assigned number and was not normalized.
- Verified PR delivery: https://github.com/HKLHaoBin/civilization-theatre/pull/14, open, base main, head issue/i5, remote head b6e52b8e1148db6e52c8eb82adbb8407f953b469.

Intended I5 files
- app/material_chain.py
- app/tests/test_issue5_cross_chain_v1.py
- app/coordinator_scheduler.py
- WORKER-RECEIPT.md
