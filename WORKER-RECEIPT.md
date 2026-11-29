# Issue #7 worker receipt

Stage
- Issue: #7 — Complete role/DM configuration and real-service seam
- Worktree: D:/Dev/src/civilization-theatre-workers/i7
- Branch: issue/i7
- Exact supplied base: 9179892d86d6344615e79c684d28ab6949ffa34c
- Source delivery commit: 15cd9f9377b093c31d6bda56c47b27755ba97a37
- PR: https://github.com/HKLHaoBin/civilization-theatre/pull/11
- PR base/head readback: main / issue/i7
- PR state at readback: OPEN
- Review: not started; no merge performed
- Fix/re-review stage: `i7-fix-r4-20261129`; the bounded teardown P2 finding is closed

Delivered files
- ISSUE7-REAL-SERVICE.md
- app/actors.py
- app/credential_adapter.py
- app/product_cli.py
- app/provider_adapter.py
- app/real_settings.py
- app/redaction.py
- app/tests/test_issue7_contract.py
- app/usage_accounting.py
- app/web/settings.html
- memory-graph.md

Implementation evidence
- ProviderRouter has independent roles and dm adapters and rejects real-mode Pi fallback.
- Product real mode binds the RealGateway through the explicit router; missing routes fail before the legacy Pi start path.
- WindowsCredentialAdapter retains the native-shaped opaque-secret boundary; InMemoryCredentialAdapter is synthetic-test-only.
- UsageJournal bounds event shape, file/line size, and request indexes; identical event replays are idempotent and conflicting replays fail with USAGE_EVENT_CONFLICT.
- Existing gateway retry budget and unknown-usage behavior are exercised through fake transports; no cost is converted from unknown to zero.
- Existing host/coordinator failure path remains the fail-closed technical-pause boundary; contract tests verify the pause hook and no-fallback route.
- Settings UI states that saving does not test a connection and real call/connection/billing acceptance is unverified.
- DM submission now honors a bound `scripted-pi` ProviderRouter when no real gateway is present; real-mode route mismatches fail closed without restoring a Pi fallback.
- `_stop()` treats the router as optional and closes a worker-free real gateway when construction bypassed `ActorHost.__init__`.
- Redaction normalizes `Set-Cookie` to `set_cookie`; mixed-case cookie-key regressions are covered.
- No credential, token, cookie, private log, database, or .env file was read. Test values are synthetic/redacted only.

Permitted checks and exits
- `python3 -m py_compile app/redaction.py app/usage_accounting.py app/provider_adapter.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/actors.py app/product_cli.py app/tests/test_issue7_contract.py` — exit 0.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs` — exit 0.
- `git diff --check` — exit 0.
- `python3 -m unittest -v app.tests.test_issue7_contract app.tests.test_real_provider967.BindingTests app.tests.test_real_provider967.SettingsTests app.tests.test_real_provider967.GatewayTests app.tests.test_real_lifecycle967.LifecycleTests` — exit 0; 29 synthetic tests passed, including the three new regressions.
- `python3 -m unittest -v app.tests.test_siwc1008_settings` — exit 0; 5 synthetic settings-lock tests passed.
- `node app/tests/test_settings992.cjs` — exit 0; 13 VM/fakeDOM contract tests passed.

Resumed fix/re-review checks
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract.ProviderRoutingTests app.tests.test_issue7_contract.RedactionAndPauseContractTests` — exit 0; 9 fake/redacted routing and redaction tests passed, including the three new regressions.
- `node --check app/web/settings.js` and `node --check app/pi_worker.mjs` — exit 0.
- `python3 -m py_compile app/actors.py app/redaction.py app/tests/test_issue7_contract.py` — exit 0.
- `git diff --check` — exit 0.
- This resumed stage made no credential, live/paid, network, model, browser, device, or database calls.

R3 fix/re-review checks
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 13 fake/redacted Issue #7 contract tests passed, including bound real-router/gateway teardown and no-double-close coverage.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs` — exit 0.
- `python3 -m py_compile app/actors.py app/redaction.py app/tests/test_issue7_contract.py` — exit 0.
- `git diff --check` — exit 0.
- This stage made no credential, live/paid, network, model, browser, device, or database calls.

R4 fix/re-review checks
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 15 fake/redacted Issue #7 contract tests passed, including adapter-close failure, gateway-close attempt, worker-stop attempt, original-error preservation, and no-double-close coverage.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract app.tests.test_real_provider967.BindingTests app.tests.test_real_provider967.SettingsTests app.tests.test_real_provider967.GatewayTests app.tests.test_real_lifecycle967.LifecycleTests` — exit 0; 33 synthetic contract tests passed.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs` — exit 0.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/actors.py app/tests/test_issue7_contract.py` — exit 0.
- `git diff --check` — exit 0.
- This stage made no credential, paid, live-service, model, browser, device, or database calls.

Additional bounded checks not used as Issue #7 acceptance
- `python3 -m unittest -v app.tests.test_web_assets` — exit 1. The unchanged pre-existing observation HTML contract expected the literal `未接入`; the failure is outside this Issue #7 scope and no web observation asset was modified.
- `python3 -m unittest -v app.tests.test_siwc992_backend` — exit 1 with 2770 synthetic SIWC boundary failures. This was not used for Issue #7 acceptance; the SIWC implementation was not changed in this stage and the failure was not investigated because I1–I6 surfaces are excluded.
- `python3 -m unittest -v app.tests.test_siwc998_cancel` — exit 1 with 3 failures and 1 error in unchanged SIWC cancellation/store cases. This was not used for Issue #7 acceptance; no SIWC file was modified.

Delivery readback
- `git push -u origin issue/i7` — exit 0.
- Remote head after source delivery: 15cd9f9377b093c31d6bda56c47b27755ba97a37.
- `gh pr create --repo HKLHaoBin/civilization-theatre --base main --head issue/i7 ...` — exit 0.
- `gh pr view 11 --json ...` — exit 0; URL and head read back as above.
- No CI, release, device, browser, live provider, Pi SDK, account, or billing acceptance was run or claimed.

Fix/re-review delivery readback
- Fix source/tests/docs commit: `a24522ae80de87f6917a93d2e77a971d4297daa1`.
- Receipt delivery commit already present: `9bf2a59e7c99b6ccc323366b366c9cf77be70efb`.
- `git push -u origin issue/i7` — exit 0; source fix commit is present on the remote branch.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json ...` — exit 0 at readback; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, base `main`, head `issue/i7`, state `OPEN`, remote head `9bf2a59e7c99b6ccc323366b366c9cf77be70efb` including the fix commit.
- No review, self-review, merge, CI, release, device, browser, live provider, account, or billing acceptance was run or claimed.

R3 fix/re-review delivery readback
- Fix source/tests commit: `3d2bbe033a22322198ed522c3c05991b540b7df6`.
- Stage receipt update is documentation-only; existing untracked worker-stage files remain uncommitted.
- `git push -u origin issue/i7` — exit 0; source/tests and receipt delivery were pushed on the same branch.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; the r3 delivery note was posted and read back before completion.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json ...` — exit 0; PR URL, base/head, OPEN state, and exact remote head were read back after delivery and are recorded in the r3 completion JSON.
- No review, self-review, merge, CI, release, device, browser, live provider, account, or billing acceptance was run or claimed.

R4 fix/re-review source delivery readback
- Fix source/tests commit: `8d9a3c4fe677979596da9313b6604f372fbcedb4`.
- The source/tests commit contains only `app/actors.py` and `app/tests/test_issue7_contract.py`; prior Issue #7 source and contract surfaces remain unchanged outside this teardown fix.
- The final receipt update remains documentation-only; existing untracked worker-stage files remain uncommitted.
- `git push -u origin issue/i7` — exit 0; source/tests commit `8d9a3c4fe677979596da9313b6604f372fbcedb4` was delivered.
- `git ls-remote origin refs/heads/issue/i7` — exact remote head read back as `8d9a3c4fe677979596da9313b6604f372fbcedb4`.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; R4 delivery comment URL read back as `https://github.com/HKLHaoBin/civilization-theatre/pull/11#issuecomment-7256021516`.
- `gh api repos/HKLHaoBin/civilization-theatre/issues/comments/7256021516` — exit 0; exact comment body and URL were read back.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json ...` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, base `main`, head `issue/i7`, state `OPEN`, and remote head `cddd658d2accb2f222b090a17e8c6081e3e88d0b` were read back. A final documentation-only receipt commit follows this readback.
- No review, self-review, merge, CI, release, device, browser, live provider, account, or billing acceptance was run or claimed.

R5 fix/re-review checks
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 19 fake/redacted Issue #7 contract tests passed, including adapter ordering, gateway cleanup after an earlier adapter failure, ownership transfer, idempotent close/retry, and original-error preservation.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/actors.py app/provider_adapter.py app/tests/test_issue7_contract.py` — exit 0.
- `git diff --check` — exit 0.
- This stage made no credential, paid, live-service, network, model, browser, device, or database calls.

R5 fix/re-review delivery readback
- Source/tests/receipt commit: `46b5fd3dc4cbf37cb313471c4873b291ef0e92a6`.
- `git push -u origin issue/i7` — exit 0; `git ls-remote origin refs/heads/issue/i7` read back exact remote head `46b5fd3dc4cbf37cb313471c4873b291ef0e92a6`.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; R5 delivery comment URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11#issuecomment-7256517639`.
- `gh api repos/HKLHaoBin/civilization-theatre/issues/11/comments` — exit 0; the exact R5 comment body and URL were read back.
- `gh api repos/HKLHaoBin/civilization-theatre/pulls/11` and `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json ...` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, base `main`, head `issue/i7`, state `OPEN`, remote head `46b5fd3dc4cbf37cb313471c4873b291ef0e92a6`.
- No review, self-review, merge, CI, release, device, browser, live provider, account, billing, or database acceptance was run or claimed.

Prior completion relay blocker (r1)
- `HERMES_COMPLETION_RELAY_STAGE_ID` was absent from the stage environment.
- The required fallback path `D:/Dev/src/civilization-theatre-workers/i7/.worker-stage-i7.json` remains absent.
- No completion JSON was fabricated or written without the actual stage ID.
- `HERMES_SESSION_ID` was available as `local-392510cf7c1139f22b8d487a15b5646b42c42066d5ac08bcc246464762ccff30`; the missing stage ID is the only relay-field blocker observed after PR/head readback.

Completion relay stage (r2)
- Stage: `i7-fix-r2-20261127`.
- Child session: `local-96a4a081b9c30128ab99a0dab331ff21e1044357257d2078e9edadb1d6380c60`.
- The r2 completion JSON is written only after the final receipt update push and exact remote-head/PR readback.

Completion relay stage (r3)
- Stage: `i7-fix-r3-20261129`.
- Child session: `local-784c68ba065b228a1e11c19b21a39d722277a9c78a10764ad5817b46ece5f020`.
- The r3 completion JSON is written only after the final receipt update push and exact remote-head/PR readback.

Completion relay stage (r4)
- Stage: `i7-fix-r4-20261129`.
- Child session: `local-5de7cf4b4744b9fa2c41c7ac3ca3c4737b4daf0758f6571eaf34280207792043`.
- The r4 completion JSON is written only after the final receipt update push and exact remote-head/PR readback.

Blockers and unverified layers
- Real Credential Manager behavior and authorized credential access remain unverified.
- Live provider/Pi calls, account authorization, model output, billing/usage confirmation, and duplicate external billing behavior remain unverified.
- Cross-process crash recovery and end-to-end technical pause acceptance remain unverified.
- CI, release packaging, browser/device acceptance, and product/world/database acceptance remain unverified.
- The PR is open for maintainer review; this worker did not self-review or merge.

The completion relay is written only after the final receipt update push and remote-head/PR readback succeed.
