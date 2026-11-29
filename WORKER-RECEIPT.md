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
