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

External delivery fields are verified separately after commit/push/PR readback and are reported in the final response.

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

Issue #5 integration-fix worker receipt — R1

Worktree
- Root: D:/Dev/src/civilization-theatre-workers/i5
- Branch: issue/i5
- Required integrated base: d982ac578113fc9bb74dbdd6422db5831068d5a2
- Candidate head before integration: 030e0fc57cd7c877f683d6e880030c3ac64a8018
- PR: https://github.com/HKLHaoBin/civilization-theatre/pull/14
- Stage: i5-fix-integration-r1-20261129
- Child session: local-64d728c535a110b4440d73565418e095e01ae332ad1f257427e6b33ebeee5826
- Independent findings: C:/Users/We3q/AppData/Local/hermes/cache/scratch/pr14-review-findings-r1.md

Integration and conflict resolution
- Verified the worktree root, branch, status, candidate head, and exact d982 base before the merge.
- Ran `git merge --no-ff --no-edit d982ac578113fc9bb74dbdd6422db5831068d5a2` — exit 1 because the historical WORKER-RECEIPT.md had one content conflict; no source conflict occurred in the I3 or I5 implementation files.
- Resolved the receipt conflict by retaining the historical I1, I3, and I5 sections and appending this integration-stage record. No source feature was selected away.
- Preserved I3's `_StorageRetryStopped` heartbeat-only path in app/actor_execution.py. A stop during EXECUTION_STORAGE_BUSY retry backoff now exits the maintenance loop cleanly instead of recording execution failure; the restored app/tests/test_issue3_heartbeat_reopen.py regression test remains present.
- Preserved I3's CoordinatorAttempt maintenance behavior in app/coordinator_execution.py and the named Coordinator run/resume methods and server routes in app/server.py.
- Preserved ProductSession.run()/resume() and product_cli run/resume subcommands in app/product_cli.py as public contracts; they continue through the existing Coordinator/world/actor path.
- Preserved the I5 cross-chain implementation in app/material_chain.py, app/tests/test_issue5_cross_chain_v1.py, and the finite 64 MiB app/coordinator_scheduler.py lifecycle bound.
- Added app/tests/test_issue5_i3_compatibility.py with focused stop-during-backoff, ProductSession run/resume, and product_cli run/resume compatibility coverage. The ProductSession/CLI tests use fakes and do not initialize a product world.

Validation commands and exits for this integration stage
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m py_compile app/actor_execution.py app/coordinator_execution.py app/product_cli.py app/server.py app/tests/test_issue3_heartbeat_reopen.py app/tests/test_issue5_i3_compatibility.py app/material_chain.py app/tests/test_issue5_cross_chain_v1.py app/coordinator_scheduler.py — exit 0
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m unittest -v app.tests.test_issue3_heartbeat_reopen app.tests.test_issue5_i3_compatibility app.tests.test_issue5_cross_chain_v1 — exit 0; 11 tests passed in 51.659 seconds
- git diff --check — exit 0 after resolving the receipt conflict and staging the intended files

Unverified layers and blockers for this integration stage
- Independent review found the two blocking regressions; no independent re-review or self-review was performed after this fix. Review status remains not-started.
- No merge to main, CI, device, browser, VM, release, native rebuild, model, paid, credential, or live service acceptance was run or claimed.
- ProductSession/CLI compatibility was verified with focused public-surface fakes, not a real product-world initialization or registered scheduler run.
- The existing I5 registered mixed-authority execution remains unverified because the prior implementation receipt records EXECUTION_STORAGE_BUSY in the registered Coordinator/ActorHost path; no broad suite was substituted for that missing acceptance.
- Existing out-of-scope marker regressions and other prior I5 blockers remain unchanged.
- Local focused cross-chain tests use temporary local SQLite fixtures only; no external database or network service was used.

Intended files in this integration commit
- app/actor_execution.py
- app/coordinator_execution.py
- app/product_cli.py
- app/server.py
- app/tests/test_issue3_heartbeat_reopen.py
- app/tests/test_issue5_i3_compatibility.py
- app/material_chain.py
- app/tests/test_issue5_cross_chain_v1.py
- app/coordinator_scheduler.py
- WORKER-RECEIPT.md

External delivery for the integrated candidate
- `git push origin issue/i5` — exit 0; remote advanced `030e0fc..215f998`.
- `git ls-remote origin refs/heads/issue/i5` — returned `215f9988e3a24cec71787d2f333ac3869d5badf8`.
- `gh pr edit 14 -R HKLHaoBin/civilization-theatre --body-file C:/Users/We3q/AppData/Local/hermes/cache/scratch/pr14-body-integration-r1.md` — exit 0; returned `https://github.com/HKLHaoBin/civilization-theatre/pull/14`.
- `gh pr view 14 -R HKLHaoBin/civilization-theatre` readback — PR 14 open, base `main`, head `issue/i5`, head SHA `215f9988e3a24cec71787d2f333ac3869d5badf8`, mergeable `MERGEABLE`, URL `https://github.com/HKLHaoBin/civilization-theatre/pull/14`.
- No merge or self-review was performed.

The required stage JSON is written only after the final receipt commit is pushed and its remote head and PR URL are read back.

Issue #6 crisis response, death, and succession — contributor implementation receipt

Stage
- Relay stage: i6-fix-r5-20261129
- Child session: local-e1b0d4b67ca1b548b202332beabe1d05ff158f024a2040841bf2b1c61f3e41ba
- Worktree: D:/Dev/src/civilization-theatre-workers/i6
- Branch: issue/i6
- Base/head at R5 entry: d982ac578113fc9bb74dbdd6422db5831068d5a2 / c45fea50e3720f68daa189367d01cdc6e71f1fad
- Candidate head read back before the R5 edit: c45fea50e3720f68daa189367d01cdc6e71f1fad.
- PR base/head read back at R5 entry: d982ac578113fc9bb74dbdd6422db5831068d5a2 / c45fea50e3720f68daa189367d01cdc6e71f1fad
- Dependency boundary: merged I1 native isolation runtime; I4/I5 soft seams were not used as authorities.

Implemented
- Added an explicit opt-in p10 crisis episode contract with bounded schema validation, fixed country identity, deterministic rule digest, bounded stimuli, delivery visibility, and outcome vocabulary.
- Added fresh 4-, 5-, and 6-country crisis scenario packs under app/data/scenarios/.
- Added durable crisis metadata for delayed messages, commands, responses, transport/provider failures, public artifacts, inheritances, transitions, death cleanup, country extinction, and cause references.
- Kept message/response text in the private payload spine; public snapshots expose only redacted metadata and content digests.
- Added crisis message, crisis command, and crisis response actions. Existing send/command actions use the crisis transport only when the episode is explicitly enabled.
- Preserved same-country king command authorization; cross-country requests remain messages followed by local independent decisions.
- Added fixed-route delayed delivery, delivery refusal, accepted/refused/unknown/concealed/uncertain response outcomes, public artifact creation, and inheritance delivery only through public artifacts.
- Connected crisis cleanup to the existing P09 death/vacancy path and crisis inheritance to the existing durable succession commit path.
- Added provider failure recording at the adjudication failure boundary and transport failure records at crisis delivery refusal.
- Extended domain-rejection action bindings for the new crisis actions without changing legacy p04/v1 behavior.
- Added actor fallback choices for independent responses to crisis messages.
- Added deterministic, privacy, authority, death/extinction, inheritance, and 4/5/6-country scenario tests.

R1 fixes
- Death cleanup now terminally cancels unresolved crisis messages and commands, removes pending delivery/timeout nodes, rejects later responses, and marks the legacy command non-deliverable.
- Delivered crisis messages now schedule a deterministic simulated-clock decision-timeout node; unanswered messages become unknown at the deadline and late responses cannot replace that terminal outcome.
- crisis_respond is guarded at state validation, adjudication compilation, and effect-application boundaries when the opt-in crisis episode is absent; legacy p04/v1 remains unsupported cleanly instead of raising KeyError.
- Valid succession appointment now recomputes public country_status at the committed revision and records restoration from extinct to active when an office is restored.
- Added four focused redacted regressions covering death cancellation, timeout/late response, non-opt-in rejection, and succession status restoration.

R2 fixes
- Succession inheritance now keeps the newly introduced successor's private message map empty at the P09 introduction revision; public artifact references, inheritance records, public transition visibility, and country_status restoration remain in the canonical crisis ledger.
- Scripted actor fallback now consumes a redacted crisis-response-deliverability flag derived from the current crisis ledger and skips every crisis/command response path for cancelled, timed-out/unknown, dead, terminal, already-responded, or otherwise non-deliverable messages.
- Provider/custom failure codes are collapsed to the bounded public category PROVIDER_FAILURE before recording; raw provider tokens, prompts, exception details, and arbitrary provider codes do not enter public crisis state.
- Added focused redacted regressions for empty successor private maps/public inheritance, terminal crisis-message deliverability, fallback suppression, and provider-failure redaction.

R3 fixes
- Restored the I3 heartbeat-only storage-backoff stop sentinel and post-backoff check in actor execution; finish/cancel during EXECUTION_STORAGE_BUSY backoff now exits cleanly without recording a false failure.
- Restored equivalent CoordinatorAttempt heartbeat stop handling, including idempotent start/lifecycle locking, so coordinator finish during storage backoff does not invoke failure/cancel children.
- Restored the d982 p04/v1 ProductSession.run()/resume() worker-wait contract, product CLI run/resume commands, and Coordinator/API run/resume delegation.
- Added focused fake/redacted R3 regressions covering succession public-artifact inheritance with an empty successor map, king/finance/marshal fallback suppression, bounded provider failure projection, actor/coordinator stop sentinels, and ProductSession/CLI run/resume compatibility.

R4 fixes
- Public adjudication traces now copy crisis_message, crisis_command, and crisis_respond effects into redacted metadata with stable text_sha256 digests; private decision/history storage and internal execution remain unchanged, and Coordinator/API state receives only the redacted trace.
- Applied one shared crisis opt-in guard at world validation, effect compilation, direct application, and crisis transport boundaries for all three crisis actions. Legacy p04/v1 actions remain unchanged; non-opt-in crisis actions reject as UNSUPPORTED before durable intent staging and do not become an adjudication technical pause.
- Added send/command to the stable TARGET_NOT_ALIVE and INVALID_TARGET domain-rejection bindings used by opt-in crisis rerouting, preserving registered activation rejection receipts for dead and self targets.
- Restored the full d982 I3 heartbeat/reopen regression file, including original-permit early retry, post-backoff deadline/no-redispatch, clean stop/join, exact 90-day pause, cold reopen identity, and continuation beyond horizon. The legacy fixture refreshes the checked-in geography source digest without weakening its assertions.
- Added focused redacted R4 coverage for public trace boundaries, non-opt-in validation/compile/apply/staging/commit behavior, and registered target-error rejection projection.

R5 fix
- Adjudicator.resolve() now identifies a decision containing a non-opt-in crisis guard and re-raises that guard's UNSUPPORTED rejection instead of converting it to ADJUDICATION_UNSUPPORTED or technical_pause(). The existing conversion remains active for ordinary unsupported adjudication effects and real provider failures.
- Added app/tests/test_i6_fix_r5.py coverage for crisis_message, crisis_command, and crisis_respond on a corrected legacy p04/v1 scenario. Each action returns UNSUPPORTED and leaves the world running without a technical diagnostic.

Exact R5 validation commands and exits
- python3 -m unittest app.tests.test_crisis app.tests.test_i6_fix_r3 app.tests.test_i6_fix_r4 app.tests.test_i6_fix_r5 app.tests.test_issue3_heartbeat_reopen -q — exit 0; 28 tests passed.
- python3 -m py_compile app/world.py app/adjudication.py app/crisis.py app/scenario.py app/actors.py app/coordinator_scheduler.py app/tests/test_crisis.py app/tests/test_i6_fix_r3.py app/tests/test_i6_fix_r4.py app/tests/test_i6_fix_r5.py app/tests/test_issue3_heartbeat_reopen.py — exit 0.
- git diff --check — exit 0.
- Deterministic preservation probe — ordinary unsupported returned ADJUDICATION_UNSUPPORTED with technical_paused; provider failure returned ADJUDICATION_FAILED with technical_paused.

Exact validation commands and exits
- python3 -m unittest app.tests.test_crisis app.tests.test_i6_fix_r3 app.tests.test_i6_fix_r4 app.tests.test_issue3_heartbeat_reopen -q — exit 0; 27 tests passed.
- python3 -m py_compile app/world.py app/adjudication.py app/crisis.py app/scenario.py app/actors.py app/coordinator_scheduler.py app/tests/test_crisis.py app/tests/test_i6_fix_r3.py app/tests/test_i6_fix_r4.py app/tests/test_issue3_heartbeat_reopen.py — exit 0.
- ruff check app/tests/test_i6_fix_r4.py app/tests/test_issue3_heartbeat_reopen.py — exit 0.
- git diff --check — exit 0.
- python3 -m unittest app.tests.test_crisis -q — exit 0; 12 tests passed.
- python3 -m unittest app.tests.test_crisis app.tests.test_i6_fix_r3 -q — exit 0; 19 tests passed.
- python3 -m py_compile app/world.py app/adjudication.py app/crisis.py app/scenario.py app/actors.py app/coordinator_scheduler.py app/tests/test_crisis.py — exit 0.
- python3 -m py_compile app/actor_execution.py app/coordinator_execution.py app/product_cli.py app/server.py app/tests/test_i6_fix_r3.py — exit 0.
- ruff check app/tests/test_crisis.py — exit 0.
- ruff check app/tests/test_i6_fix_r3.py — exit 0.
- git diff --check — exit 0.
- python3 -m compileall -q app — timed out at 300 seconds; exit 124. This was not used as a focused acceptance result; modified modules passed py_compile.

Existing-suite results and blockers
- python3 -m unittest app.tests.test_scenario app.tests.test_world — exit 1. The checkout lacks app/evidence/p011-prepared-scenarios/iron-4.json, iron-5.json, and iron-6.json plus other baseline evidence; world initialization also reports the pre-existing scenario/geography source-digest mismatch. No crisis test failure was inferred from this run.
- python3 -m unittest app.tests.test_lifecycle_product1087 -q — exit 1 under the configured Python 3.14.9 because the suite's Python-version-sensitive AST marker expects an older ast.dump shape (`keywords=[]`). The available Python 3.10.6 interpreter cannot import the current tree because coordinator startup fails at the pre-existing `SQLITE_BUSY` consumer-capture key. Full P09 product coverage is therefore unverified locally.
- ruff check app/world.py app/adjudication.py — exit 1 on the existing codebase lint baseline (196 findings in this run, including import/order, broad-exception, and dict-constructor findings). The focused regression file passes.
- Existing baseline scenario/P09 evidence and Python-version-sensitive suite blockers from the implementation stage remain unverified; no new claim is made for those layers.
- python3 -m unittest app.tests.test_adjudication -q — exit 1; 13 setup errors from the pre-existing default iron-4 geography SOURCE_DRIFT digest mismatch; no R5 assertion failure was reached.
- No application live provider, model, browser, device, VM, CI, paid call, external database, or release packaging action was run.
- No review, self-review, merge, force-push, or history rewrite was performed.

Assumptions and compatibility boundaries
- Crisis behavior is opt-in only through crisis_episode; scenarios without it retain the existing public state shape and legacy p04/v1 behavior.
- Crisis scenarios require explicit schema 2/3 country definitions plus p04-event-wakeup-v2-lifecycle and p09-lifecycle-v1.
- Existing P09 death, vacancy, succession, CAS, snapshots, event queue, window, actor-private, provider, and native isolation boundaries remain authoritative.
- I4/I5 soft contracts are not treated as world-fact authorities.
- Inheritance carries only durable public artifact references and public transition records; no private session, raw command, secret, or successor message-map append is used for former-office artifacts.
- Existing baseline evidence/hash/toolchain blockers remain open and are not replaced with fabricated success.

Intended files
- app/world.py
- app/actors.py
- app/adjudication.py
- app/actor_execution.py
- app/coordinator_execution.py
- app/product_cli.py
- app/server.py
- app/tests/test_crisis.py
- app/tests/test_i6_fix_r3.py
- app/coordinator_scheduler.py
- app/tests/test_i6_fix_r4.py
- app/tests/test_i6_fix_r5.py
- app/tests/test_issue3_heartbeat_reopen.py
- WORKER-RECEIPT.md

Not staged by design
- WORKER-PROMPT-R1.md
- WORKER-FIX-PROMPT-R1.md
- WORKER-FIX-PROMPT-R2.md
- WORKER-STAGE-i6-r1.log
- WORKER-STAGE-i6-fix-r1.log
- WORKER-STAGE-i6-fix-r2.log
- WORKER-STAGE-i6-fix-r3.log
- .worker-stage-i6-fix-r3.json
- .worker-stage-i6-fix-r4.json
- WORKER-FIX-PROMPT-R4.md
- WORKER-STAGE-i6-fix-r4.log
- WORKER-FIX-PROMPT-R5.md
- WORKER-STAGE-i6-fix-r5.log
- .worker-stage-i6-fix-r5.json
- .worker-stage-i6-r1.json
- .worker-stage-i6-fix-r2.json
- Any cache, scratch, credential, environment, database, or build output.

External delivery
- Initial implementation commit and PR #15 remain the parent delivery recorded above.
- R1 fix commit: 2590f39c1d2522e5972bea01710972ddf042ff89.
- R2 fix commit: 78905e4cdd0874a0bd731576ce5349db2eaf248f.
- `git ls-remote origin refs/heads/issue/i6` read back the exact R2 source/test head as 78905e4cdd0874a0bd731576ce5349db2eaf248f.
- PR URL read back: https://github.com/HKLHaoBin/civilization-theatre/pull/15.
- PR R2 delivery comment read back: https://github.com/HKLHaoBin/civilization-theatre/pull/15#issuecomment-7261839737.
- R3 source/test commit: be9360fa773b5db151c5926b9b6e5d03ef48759b.
- R3 delivery comment read back: https://github.com/HKLHaoBin/civilization-theatre/pull/15#issuecomment-7262552070.
- R4 source/test commit: ce3e3936c86f08fe84b08aea118cbc62cf97ae01.
- R4 delivery comment read back: https://github.com/HKLHaoBin/civilization-theatre/pull/15#issuecomment-7263520459.
- R5 fix source/test/receipt commit: 056d4453e805324ef4dff85733aa4a92efb8a7f1.
- `git ls-remote origin refs/heads/issue/i6` read back the exact R5 functional head as 056d4453e805324ef4dff85733aa4a92efb8a7f1.
- R5 PR delivery comment read back: https://github.com/HKLHaoBin/civilization-theatre/pull/15#issuecomment-7264313954.
- PR #15 URL and base/head read back after delivery: https://github.com/HKLHaoBin/civilization-theatre/pull/15; d982ac578113fc9bb74dbdd6422db5831068d5a2 / 056d4453e805324ef4dff85733aa4a92efb8a7f1.
- The final receipt-only remote head is written to `.worker-stage-i6-fix-r4.json` only after its own exact remote readback; no value is inferred here.
- No merge, approval, self-review, force-push, or history rewrite was performed.
- Completion relay JSON is written only after verified delivery; no fabricated receipt values are used.

Issue #6 integration-only worker receipt — integrate current main R1

Worktree
- Root: D:/Dev/src/civilization-theatre-workers/i6
- Branch: issue/i6
- PR: https://github.com/HKLHaoBin/civilization-theatre/pull/15
- Stage: i6-integrate-main-r1-20261129
- Child session: local-9e1078d56c41de6e1954a1bee3e8e8a1e8ad091aa2d6e00e5e5e6832f41c8ba4
- Previous reviewed base: d982ac578113fc9bb74dbdd6422db5831068d5a2
- Integration base fetched from origin/main: b58a15ec1c0f74d0fc8ae07871e48d49b71f2774
- issue/i6 head before integration: 437a0287f3b3b4926439c804f23ad3370495928e

Integration and conflict resolution
- Verified the worktree root, branch, status, and exact pre-merge issue/i6 head before changing tracked files. Twenty-one existing untracked worker prompts, logs, stage receipts, and acceptance artifacts were left in place.
- Ran `git fetch origin refs/heads/main:refs/remotes/origin/main` — exit 0; `origin/main` read back as `b58a15ec1c0f74d0fc8ae07871e48d49b71f2774`, and `origin/issue/i6` read back as `437a0287f3b3b4926439c804f23ad3370495928e`.
- Ran `git merge --no-edit refs/remotes/origin/main` — the merge stopped only for content conflicts in `WORKER-RECEIPT.md` and add/add conflicts in `app/tests/test_issue3_heartbeat_reopen.py`. The I5 material-chain files and I6 implementation files auto-merged without source conflict.
- Resolved `WORKER-RECEIPT.md` by retaining the complete I1, I3, and I5 receipt history from the fetched main side, the complete I6 R1–R5 receipt history from issue/i6, and this integration record. No receipt history or implementation contract was discarded.
- Resolved `app/tests/test_issue3_heartbeat_reopen.py` by retaining the I6 geography-digest refresh required by the exact 90-day reopen regression and the compatible import set. The I3 heartbeat/reopen assertions and main-side test body remain present.
- Preserved the I6 crisis source/tests, I3 heartbeat/ProductSession/CLI compatibility, I5 `material_chain.py` and cross-chain tests, the finite lifecycle bound, and all pre-existing untracked worker artifacts. No reset, clean, force-push, commit drop, or history rewrite was used.

Validation commands and exits
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m py_compile app/world.py app/actors.py app/adjudication.py app/crisis.py app/scenario.py app/actor_execution.py app/coordinator_execution.py app/coordinator_scheduler.py app/product_cli.py app/server.py app/material_chain.py app/tests/test_crisis.py app/tests/test_i6_fix_r3.py app/tests/test_i6_fix_r4.py app/tests/test_i6_fix_r5.py app/tests/test_issue3_heartbeat_reopen.py app/tests/test_issue5_i3_compatibility.py app/tests/test_issue5_cross_chain_v1.py — exit 0.
- TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m unittest -v app.tests.test_crisis app.tests.test_i6_fix_r3 app.tests.test_i6_fix_r4 app.tests.test_i6_fix_r5 app.tests.test_issue3_heartbeat_reopen app.tests.test_issue5_i3_compatibility app.tests.test_issue5_cross_chain_v1 — first post-merge run exit 1 with four I5 SOURCE_DRIFT fixture-setup errors; after the test-only digest refresh below, the final rerun exit 0; 35 tests passed in 47.317 seconds.
- git diff --check — exit 0.
- The I5 synthetic test fixture now binds each temporary scenario to the checked-out `app/data/geography.json` bytes before `WorldStore.initialize()`. This preserves the strict production SOURCE_DRIFT check without changing I5 production contracts or weakening the assertions.

Unverified layers and blockers
- No independent review or self-review was performed; review status remains not-started.
- PR #15 was not merged by this worker. CI, browser, device, VM, release, native rebuild, model, paid, credential, and live-service acceptance remain outside this stage.
- Existing baseline blockers recorded in the preserved I1/I3/I5/I6 receipt history remain unchanged unless a post-resolution command explicitly verifies otherwise.

External delivery
- Integration merge commit: `7d71ef3411351017f3f1fbe0917018e21b8b03cf`, with parents `437a0287f3b3b4926439c804f23ad3370495928e` and `b58a15ec1c0f74d0fc8ae07871e48d49b71f2774`.
- `git push origin issue/i6` — exit 0; remote advanced `437a028..7d71ef3`.
- `git ls-remote origin refs/heads/issue/i6` — returned `7d71ef3411351017f3f1fbe0917018e21b8b03cf`.
- `gh pr edit 15 -R HKLHaoBin/civilization-theatre --body-file C:/Users/We3q/AppData/Local/hermes/cache/scratch/pr15-body-integration-r1.md` — exit 0; returned `https://github.com/HKLHaoBin/civilization-theatre/pull/15`.
- `gh pr view 15 -R HKLHaoBin/civilization-theatre` readback after the integration push — PR 15 open, base `main` at `b58a15ec1c0f74d0fc8ae07871e48d49b71f2774`, head `issue/i6` at `7d71ef3411351017f3f1fbe0917018e21b8b03cf`, `mergeable=MERGEABLE`, `mergeStateStatus=CLEAN`, URL `https://github.com/HKLHaoBin/civilization-theatre/pull/15`.
- The receipt-only follow-up commit carrying this final delivery record is pushed separately; its final remote head is read back before the relay JSON is written.

The required stage JSON is written only after the final remote head, PR URL, and mergeability are independently read back; no receipt value is inferred.

Issue #6 post-integration privacy fix/re-review stage — R6

Worktree
- Root: D:/Dev/src/civilization-theatre-workers/i6
- Branch: issue/i6
- PR: https://github.com/HKLHaoBin/civilization-theatre/pull/15
- Stage: i6-fix-r6-20261129
- Child session: local-7da211a8e0d9ae485de00bdf595b9dec06a4107005f02c5b2ae9dc955ac3166d
- Candidate head before this fix: 7dcc001d3ce9ce85fa61ebf4c71918380f0c1710
- Integrated base preserved: b58a15ec1c0f74d0fc8ae07871e48d49b71f2774
- Independent finding: C:/Users/We3q/AppData/Local/hermes/cache/scratch/pr15-review-findings-r6.md

Finding and constrained fix
- The remaining finding was that opt-in crisis rerouting sent ordinary `send` and `command` effects through crisis transport while `_public_trace_effect` left their raw `text` in public causality.
- `_public_trace_effect` now accepts the snapshot's crisis opt-in state and redacts rerouted `send` and `command` text to the existing stable `text_sha256` metadata. Explicit crisis actions retain the existing redaction, and legacy non-opt-in `send`/`command` trace behavior remains unchanged.
- `Adjudicator.trace()` now applies that opt-in-aware projection to both recorded decisions and committed effects. `Coordinator.snapshot()` continues to expose only the adjudicator trace, so its public causality snapshot receives the same redaction.
- Added `app/tests/test_i6_fix_r6.py` with fake trace rows covering both rerouted actions, stable digests, raw-text absence from `Adjudicator.trace()`, and raw-text absence from the Coordinator public snapshot.
- Preserved the merged I5 cross-chain implementation and tests, the I3 heartbeat/reopen and ProductSession/CLI contracts, and all prior I6 crisis contracts.

Validation commands and exits
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m unittest -v app.tests.test_i6_fix_r6` — exit 0; 1 test passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m unittest -v app.tests.test_crisis app.tests.test_i6_fix_r3 app.tests.test_i6_fix_r4 app.tests.test_i6_fix_r5 app.tests.test_i6_fix_r6 app.tests.test_issue3_heartbeat_reopen app.tests.test_issue5_i3_compatibility app.tests.test_issue5_cross_chain_v1` — exit 0; 36 tests passed in 48.778 seconds.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -m py_compile app/adjudication.py app/world.py app/crisis.py app/server.py app/tests/test_i6_fix_r4.py app/tests/test_i6_fix_r5.py app/tests/test_i6_fix_r6.py app/tests/test_issue3_heartbeat_reopen.py app/tests/test_issue5_i3_compatibility.py app/tests/test_issue5_cross_chain_v1.py app/material_chain.py app/coordinator_scheduler.py` — exit 0.
- `git diff --check` — exit 0.

Intended files in the R6 source/test/receipt delivery
- app/adjudication.py
- app/tests/test_i6_fix_r6.py
- WORKER-RECEIPT.md

Unverified layers and blockers
- No independent review or self-review was performed; review status remains not-started.
- No merge, CI, browser, device, VM, release, native rebuild, model, paid, credential, live provider, or external database acceptance was run or claimed.
- Existing baseline blockers recorded in the preserved I1/I3/I5/I6 receipt history remain unchanged.

External delivery
- R6 source/test/receipt commit: `dcd3dbb9b52f0012bc3c357ac43b67ffe48f46b4`.
- `git push origin issue/i6` — exit 0; remote advanced `7dcc001..dcd3dbb`.
- `git ls-remote origin refs/heads/issue/i6` — returned `dcd3dbb9b52f0012bc3c357ac43b67ffe48f46b4`.
- `gh pr edit 15 -R HKLHaoBin/civilization-theatre --body-file C:/Users/We3q/AppData/Local/hermes/cache/scratch/pr15-body-fix-r6.md` — exit 0; returned `https://github.com/HKLHaoBin/civilization-theatre/pull/15`.
- `gh pr view 15 -R HKLHaoBin/civilization-theatre` readback after the R6 push/body update — PR 15 open, base `main` at `b58a15ec1c0f74d0fc8ae07871e48d49b71f2774`, head `issue/i6` at `dcd3dbb9b52f0012bc3c357ac43b67ffe48f46b4`, `mergeable=MERGEABLE`, `mergeStateStatus=CLEAN`, URL `https://github.com/HKLHaoBin/civilization-theatre/pull/15`.
- This final receipt update is delivered in a follow-up receipt commit; its remote head is read back again before the required stage JSON is written.
- No merge or self-review was performed.
