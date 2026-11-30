
# Issue #7 worker receipt

R14 constrained fix scope and implementation
- Stage: `i7-fix-r14-20261129`; child session: `local-8c390425a6710d70c3f902a36644b28858842671def4a525e3214cea779258f5`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i7`, `issue/i7`, `ce35182bcfbb6a35ffd52a8668917697f8544068`; required base `d982ac578113fc9bb74dbdd6422db5831068d5a2` is an ancestor.
- Preserved the existing linked worktree and every pre-existing untracked worker prompt, log, and completion JSON. No reset, clean, discard, overwrite, merge, or rebase was performed.
- `Coordinator.close()` now retains the original host/worker cleanup error while its finally-equivalent path joins the coordinator worker, finishes the heartbeat attempt, releases the captured coordinator permit when maintenance is joined, and computes `cleanup_pending` from all remaining retryable state. A failed host close remains retryable and cannot falsely complete coordinator shutdown.
- `ProviderRouter` now deduplicates pending ownership and deferred/admitted cleanup fences by underlying resource identity. Distinct `RealProviderAdapter` wrappers around one gateway therefore produce one pending owner and one gateway close attempt; route retirement and dispatch leases still cover every wrapper.
- Added focused fake/redacted regressions for Coordinator common teardown after a host cleanup failure and non-idempotent gateway ownership through both `close()` and `close_resource()`.
- Intended source/tests/receipt files: `app/server.py`, `app/provider_adapter.py`, `app/tests/test_issue7_contract.py`, and `WORKER-RECEIPT.md`.
- No credential, token, cookie, private log, database, live/paid provider, network, model, browser, device, or CI call was made. GitHub transport is limited to the explicitly requested PR delivery.

R14 permitted checks and exits
- The two new focused regressions repeated 25 times — exit 0 on every repetition; 50 test cases passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 48 fake/redacted Issue #7 contract tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract app.tests.test_real_provider967.BindingTests app.tests.test_real_provider967.SettingsTests app.tests.test_real_provider967.GatewayTests app.tests.test_real_lifecycle967.LifecycleTests` — exit 0; 66 synthetic provider/lifecycle/Issue #7 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/server.py app/actors.py app/provider_adapter.py app/tests/test_issue7_contract.py app/actor_execution.py app/redaction.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/product_cli.py` — exit 0.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs && node app/tests/test_settings992.cjs` — exit 0; 13 VM/fakeDOM contract tests passed.
- `git diff --check` — exit 0.
- No self-review, independent review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed; review remains `not-started`.

R14 delivery readback
- Source/tests/receipt delivery commit: `b799e12cd11c3323f17509c78a4d157acf65bef6`.
- `git push origin issue/i7` — exit 0; `git ls-remote origin refs/heads/issue/i7` read back exact source-delivery head `b799e12cd11c3323f17509c78a4d157acf65bef6`.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; R14 delivery comment URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11#issuecomment-7266803143`.
- `gh api repos/HKLHaoBin/civilization-theatre/issues/comments/7266803143` — exit 0; exact R14 comment body and URL were read back.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json url,state,baseRefName,baseRefOid,headRefName,headRefOid` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, state `OPEN`, base `main` / `d982ac578113fc9bb74dbdd6422db5831068d5a2`, head `issue/i7` / `b799e12cd11c3323f17509c78a4d157acf65bef6`.
- This final receipt follow-up is documentation-only after the verified source/tests push and PR delivery note. Its final receipt commit and remote head must be read back separately before the completion relay is written.
- Review remains `not-started`; no self-review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed.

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
- Current replacement fix stage: `i7-fix-r13-20261129`; verifies the R13 UsageJournal per-write symlink guard; independent review remains not started

R13 constrained fix scope and implementation
- Stage: `i7-fix-r13-20261129`; child session: `local-43330a19b0a599999b51dc74f8aa3d0241a754aae040ab943219fffd855bd28a`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i7`, `issue/i7`, `35748ec9658193e06cc66ee9c887f1e3299f2e40`; required review base `d982ac578113fc9bb74dbdd6422db5831068d5a2` is an ancestor and remains the PR base.
- Preserved the existing linked worktree, all prior I7/I3 source, and every pre-existing untracked worker prompt, log, and completion JSON. No reset, clean, discard, overwrite, merge, rebase, or unrelated deletion was performed.
- `UsageJournal.append()` now revalidates `provider-usage.jsonl` after `_load()` and again immediately before opening it. A path replaced by a symlink after the first append therefore fails closed with `INVALID_USAGE_FILE` even while `_loaded` is true, without changing bounded-write or existing error semantics.
- Added the focused fake/redacted regression `test_usage_journal_rechecks_symlink_before_each_append`: it writes once, replaces the journal path with a symlink to a synthetic target, proves the second append fails closed, and verifies the target bytes are unchanged.
- Intended source/tests/receipt files: `app/usage_accounting.py`, `app/tests/test_issue7_contract.py`, and `WORKER-RECEIPT.md`.
- No credential, token, cookie, private log, database, live/paid provider, model, browser, device, or CI call was made. GitHub transport is limited to the explicitly requested PR delivery.

R13 permitted checks and exits
- The focused symlink regression repeated 25 times — exit 0 on every repetition; 25 test cases passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 46 fake/redacted Issue #7 contract tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract app.tests.test_real_provider967.BindingTests app.tests.test_real_provider967.SettingsTests app.tests.test_real_provider967.GatewayTests app.tests.test_real_lifecycle967.LifecycleTests` — exit 0; 64 synthetic provider/lifecycle/Issue #7 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/usage_accounting.py app/tests/test_issue7_contract.py app/actors.py app/provider_adapter.py app/actor_execution.py app/redaction.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/product_cli.py` — exit 0.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs && node app/tests/test_settings992.cjs` — exit 0; 13 VM/fakeDOM contract tests passed.
- `git diff --check` — exit 0.
- No self-review, independent review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed; review remains `not-started`.

R13 delivery readback
- Source/tests/receipt delivery commit: `247275c892ad50c06f4a6757c6c374200109be93`.
- `git push origin issue/i7` — exit 0; `git ls-remote origin refs/heads/issue/i7` read back exact source-delivery head `247275c892ad50c06f4a6757c6c374200109be93`.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; R13 delivery comment URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11#issuecomment-7265963101`.
- `gh api repos/HKLHaoBin/civilization-theatre/issues/comments/7265963101` — exit 0; exact R13 comment body and URL were read back.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json url,state,baseRefName,baseRefOid,headRefName,headRefOid` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, state `OPEN`, base `main` / `d982ac578113fc9bb74dbdd6422db5831068d5a2`, head `issue/i7` / `247275c892ad50c06f4a6757c6c374200109be93`.
- This receipt readback update is documentation-only after the verified source/tests push and PR comment. Its final receipt commit and remote head must be read back separately before the completion relay is written.
- Review remains `not-started`; no self-review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed.

R11 constrained fix scope and implementation
- Stage: `i7-fix-r11-20261129`; child session: `local-0eeee8ae748f92dd319fbb6037e15ffe9a3e08e918b241a84fe39f3f5bcd9276`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i7`, `issue/i7`, `0a558530b62eb383be16311a2e4ba9aa1d68b4c1`; required base `d982ac578113fc9bb74dbdd6422db5831068d5a2` remains the PR base and ancestor.
- Preserved the existing linked worktree and every pre-existing untracked worker prompt, log, and completion JSON. No reset, clean, discard, overwrite, merge, or rebase was performed.
- `ProviderRouter.close_resource()` now retires each resource-owned adapter route before cleanup bookkeeping can remove it. `_route()` and `_begin_dispatch()` reject both fresh and captured dispatches for that retired adapter, closing the capture-to-begin gap without retiring unrelated routes; admitted leases and deferred cleanup remain retryable.
- `_cancel_lifecycle()` now captures router/gateway cancellation failures, while `ActorHost.close()` still transfers provider ownership, runs worker teardown, records pending owners, refreshes cleanup state, and re-raises the captured cleanup failure with later cleanup failures noted.
- Cleanup refresh now observes live Attempt heartbeat/provider-call threads. Actor finalization moves any still-live Attempt thread/calls into pending-thread bookkeeping before clearing the active Attempt, so close cannot report completion while provider work remains live.
- Added three fake/redacted regressions covering delayed role/DM route capture, lifecycle router-close failure with common teardown, and a blocked Attempt.call that keeps close retryable until quiescence.
- Intended source/tests/docs: `app/actors.py`, `app/provider_adapter.py`, `app/tests/test_issue7_contract.py`, and `WORKER-RECEIPT.md`.
- No credential, token, cookie, private log, database, live/paid provider, network, model, browser, device, or CI call was made.

R11 permitted checks and exits
- Entry-candidate control run: the three new regressions failed as expected — 4 assertion failures across 3 test methods — before the source fix.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract.ProviderRoutingTests.test_router_close_resource_retires_capture_gap_before_adapter_dispatch app.tests.test_issue7_contract.ProviderRoutingTests.test_lifecycle_router_close_failure_still_runs_common_host_teardown app.tests.test_issue7_contract.ProviderRoutingTests.test_close_keeps_live_attempt_provider_call_pending_until_quiescent` — exit 0; 3 focused regressions passed.
- The three new regressions repeated 25 times — exit 0 on every repetition; 75 test cases passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 44 fake/redacted Issue #7 contract tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract app.tests.test_real_provider967.BindingTests app.tests.test_real_provider967.SettingsTests app.tests.test_real_provider967.GatewayTests app.tests.test_real_lifecycle967.LifecycleTests` — exit 0; 62 synthetic provider/lifecycle/Issue #7 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/actors.py app/provider_adapter.py app/tests/test_issue7_contract.py app/actor_execution.py app/redaction.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/product_cli.py` — exit 0.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs && node app/tests/test_settings992.cjs` — exit 0; 13 VM/fakeDOM contract tests passed.
- `git diff --check` — exit 0.
- No self-review, independent review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed; review remains `not-started`.
- Source/tests/receipt delivery commit: `95037b0affd800d2df8a9b017d0f8385b9cf94d0`.

R11 delivery readback
- `git push origin issue/i7` — exit 0; `git ls-remote origin refs/heads/issue/i7` read back exact source-delivery head `95037b0affd800d2df8a9b017d0f8385b9cf94d0`.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json url,state,baseRefName,baseRefOid,headRefName,headRefOid` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, state `OPEN`, base `main` / `d982ac578113fc9bb74dbdd6422db5831068d5a2`, head `issue/i7` / `95037b0affd800d2df8a9b017d0f8385b9cf94d0`.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; R11 delivery comment URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11#issuecomment-7264536794`.
- `gh api repos/HKLHaoBin/civilization-theatre/issues/comments/7264536794` — exit 0; exact R11 comment body and URL were read back.
- This receipt-only follow-up is pushed after the verified source delivery. Its final remote head is read back separately and bound only in `.worker-stage-i7-fix-r11.json`; review remains `not-started` and no merge was performed.
- No self-review, independent review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed.
- The completion relay is written only after the final receipt push and exact remote-head/PR readback.


R12 constrained fix scope and implementation
- Stage: `i7-fix-r12-20261129`; child session: `local-3fd607a53f2c248b3f501eeb0f0154f2b3168a9f92c4d6b846bbedcec394d850`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i7`, `issue/i7`, `88caaab90fd24c3b2d008c80ea3b973f324a1601`; required review base `d982ac578113fc9bb74dbdd6422db5831068d5a2` remains the PR base and ancestor.
- Preserved the existing linked worktree and every pre-existing untracked worker prompt, log, and completion JSON. No reset, clean, discard, stash, overwrite, merge, or rebase was performed.
- `_DispatchLease.admit_call()` now checks the adapter route's retired state under the same router close lock that `close_resource()` uses to retire routes. A delayed adapter method lookup therefore fails with `PROVIDER_ROUTER_CLOSED` before invocation after resource retirement.
- A retired adapter remains in `_close_pending` when the lease is blocked, so the failed admission leaves cleanup retryable; the later close retry closes the adapter exactly once. Prior router-wide close admission semantics remain unchanged.
- Added the focused fake/redacted delayed method-lookup regression `test_router_close_resource_rejects_delayed_method_lookup_after_route_retirement`, proving `close_resource()` returns `blocked`, no adapter call occurs after retirement, the existing closed/cancellation code is raised, and pending cleanup completes on retry.
- Intended source/tests/docs: `app/provider_adapter.py`, `app/tests/test_issue7_contract.py`, and `WORKER-RECEIPT.md`.
- No credential, token, cookie, private log, database, live/paid provider, network, model, browser, device, or CI call was made.

R12 permitted checks and exits
- Entry-candidate control run: the new regression failed before the source fix because delayed lookup reached the adapter call boundary instead of raising `PROVIDER_ROUTER_CLOSED`.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract.ProviderRoutingTests.test_router_close_resource_rejects_delayed_method_lookup_after_route_retirement` — exit 0; focused regression passed.
- The focused regression repeated 25 times — exit 0 on every repetition; 25 test cases passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 45 fake/redacted Issue #7 contract tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract app.tests.test_real_provider967.BindingTests app.tests.test_real_provider967.SettingsTests app.tests.test_real_provider967.GatewayTests app.tests.test_real_lifecycle967.LifecycleTests` — exit 0; 63 synthetic provider/lifecycle/Issue #7 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/actors.py app/provider_adapter.py app/tests/test_issue7_contract.py app/actor_execution.py app/redaction.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/product_cli.py` — exit 0.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs && node app/tests/test_settings992.cjs` — exit 0; 13 VM/fakeDOM contract tests passed.
- `git diff --check` — exit 0.
- No self-review, independent review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed; review remains `not-started`.

R12 delivery readback
- Source/tests/receipt delivery commit: `084f8ef8fae8a2eb7a961a7e357262c6ea43c430`.
- `git push origin issue/i7` — exit 0; `git ls-remote origin refs/heads/issue/i7` read back exact source-delivery head `084f8ef8fae8a2eb7a961a7e357262c6ea43c430`.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json url,state,baseRefName,baseRefOid,headRefName,headRefOid` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, state `OPEN`, base `main` / `d982ac578113fc9bb74dbdd6422db5831068d5a2`, head `issue/i7` / `084f8ef8fae8a2eb7a961a7e357262c6ea43c430`.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; R12 delivery comment URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11#issuecomment-7265088342`.
- `gh api repos/HKLHaoBin/civilization-theatre/issues/comments/7265088342` — exit 0; exact R12 comment body and URL were read back.
- This receipt follow-up is documentation-only and follows the verified source delivery. Its final remote head is read back separately and bound only in `.worker-stage-i7-fix-r12.json`; review remains `not-started` and no merge was performed.
- No self-review, independent review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed.

R8 replacement scope and implementation
- Stage: `i7-fix-r8-20261129`; child session: `local-003247fa667fd92c1e0451015b1b397e43b8405bfc412f811680433d08a06f82`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i7`, `issue/i7`, local and remote `0f9e9d43583a6ac84911ef471c7cdc708b1b2ef2`; required base `d982ac578113fc9bb74dbdd6422db5831068d5a2` is the PR base and ancestor.
- Preserved the existing linked worktree and every pre-existing untracked worker prompt, log, and completion JSON. No main merge/rebase or other worktree change was performed.
- Finding 1: direct real-gateway role/DM dispatch captures a provider generation and registers a short ownership transition under `_worker_lock`; close/retirement increments the generation before clearing the owner, so a captured late role/DM request fails closed before `RealGateway.role()`/`dm()`.
- Finding 2: ProviderRouter now fences route generations and tracks in-flight dispatches without holding `_close_lock` across adapter role/DM calls. Retirement can proceed while an adapter is blocked; cleanup retains an explicitly pending router until the blocked dispatch exits, then a later close retry completes it.
- Provider shutdown cleanup no longer holds the host worker lock across provider close hooks; the existing original-error, failed-owner retry, no-double-close, and cleanup-pending semantics remain intact.
- Focused fake/redacted regressions cover direct gateway late role/DM dispatch and blocked provider cancellation/retirement.
- Intended source/tests/docs: `app/actors.py`, `app/provider_adapter.py`, `app/tests/test_issue7_contract.py`, `WORKER-RECEIPT.md`, and `memory-graph.md`.
- No credential, token, cookie, private log, database, live/paid provider, network, model, browser, device, or CI call was made.

R8 permitted checks and exits
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract.ProviderRoutingTests` — exit 0; 28 focused provider-routing tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 35 fake/redacted Issue #7 contract tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_real_provider967.BindingTests app.tests.test_real_provider967.SettingsTests app.tests.test_real_provider967.GatewayTests app.tests.test_real_lifecycle967.LifecycleTests` — exit 0; 18 synthetic real-provider/lifecycle tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/actors.py app/provider_adapter.py app/tests/test_issue7_contract.py app/actor_execution.py app/redaction.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/product_cli.py` — exit 0.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs && node app/tests/test_settings992.cjs` — exit 0; 13 VM/fakeDOM contract tests passed.
- `git diff --check` — exit 0.
- No self-review, independent review, merge, CI, release, device, browser, live provider, account, or billing acceptance was run or claimed.

R8 source delivery readback
- Source/tests/docs commit: `cd0aacaae44c6e197ec038debc3257a86aa4580b`.
- `git push origin issue/i7` — exit 0; `git ls-remote origin refs/heads/issue/i7` read back exact source-delivery head `cd0aacaae44c6e197ec038debc3257a86aa4580b`.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; R8 delivery comment URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11#issuecomment-7261238814`.
- `gh api repos/HKLHaoBin/civilization-theatre/issues/comments/7261238814` — exit 0; exact R8 comment body and URL were read back.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json url,state,baseRefName,baseRefOid,headRefName,headRefOid` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, state `OPEN`, base `main` / `d982ac578113fc9bb74dbdd6422db5831068d5a2`, head `issue/i7` / `cd0aacaae44c6e197ec038debc3257a86aa4580b`.
- A final documentation-only receipt commit follows this readback; review remains `not-started`; no merge, CI, release, device, real provider, account, or billing acceptance was run or claimed.

R9 constrained fix scope and implementation
- Stage: `i7-fix-r9-20261129`; child session: `local-533039e6ef61e3bf6c238574d7d403658fedbc70bdb783bf9cda859493110878`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i7`, `issue/i7`, `023e3e842ca2b7db6a1f42fb83add0b157fb657c`; required review base `d982ac578113fc9bb74dbdd6422db5831068d5a2` is the PR base and ancestor.
- Preserved the existing linked worktree and every pre-existing untracked worker prompt, log, and completion JSON. No main merge/rebase or other worktree change was performed.
- The lifecycle path now captures the direct gateway's provider generation through the existing ownership snapshot and dispatches DM through `_dispatch_real_gateway()`. The same worker-lock generation/owner check now runs immediately before `gateway.dm()`, so close/retirement rejects a stale lifecycle dispatch before it reaches the retired gateway.
- Added a fake/redacted lifecycle-close race that pauses after the lifecycle IO check, retires/closes the gateway, resumes dispatch, and proves no DM call reaches the retired gateway while host close completes with existing cleanup state.
- Intended source/tests/docs: `app/actors.py`, `app/tests/test_issue7_contract.py`, `WORKER-RECEIPT.md`, and `memory-graph.md`.
- No credential, token, cookie, private log, database, live/paid provider, network, model, browser, device, or CI call was made.

R9 permitted checks and exits
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract.ProviderRoutingTests.test_lifecycle_gateway_capture_after_close_fails_before_retired_dm_dispatch` — exit 0; focused lifecycle-close regression passed.
- The focused lifecycle-close regression repeated 25 times with exit 0 on every repetition.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 36 fake/redacted Issue #7 contract tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/actors.py app/provider_adapter.py app/tests/test_issue7_contract.py app/actor_execution.py app/redaction.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/product_cli.py && node --check app/web/settings.js && node --check app/pi_worker.mjs && node app/tests/test_settings992.cjs && git diff --check` — exit 0; 13 VM/fakeDOM settings tests passed.
- No self-review, independent review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed; review remains `not-started`.

R9 delivery readback
- Source/tests/docs commit: `cf74c87a5958be87af06c0524154a94198cc3d2d`; it contains only `app/actors.py`, `app/tests/test_issue7_contract.py`, `WORKER-RECEIPT.md`, and `memory-graph.md` for this R9 stage.
- `git push origin issue/i7` — exit 0; `git ls-remote origin refs/heads/issue/i7` read back exact source-delivery head `cf74c87a5958be87af06c0524154a94198cc3d2d`.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; R9 delivery comment URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11#issuecomment-7262288624`.
- `gh api repos/HKLHaoBin/civilization-theatre/issues/comments/7262288624` — exit 0; exact R9 comment body and URL were read back.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json ...` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, state `OPEN`, base `main` / `d982ac578113fc9bb74dbdd6422db5831068d5a2`, head `issue/i7` / `cf74c87a5958be87af06c0524154a94198cc3d2d`.
- This receipt update is the documentation-only follow-up to the verified source delivery. The final remote head after this receipt update is read back separately and is bound only in the required R9 completion JSON; review remains `not-started` and no merge was performed.

R9 recovery scope and validation
- Stage: `i7-fix-r9-recovery-20261129`; child session: `local-533158ef5d18c0eebe03dea50645f4c2ad8c891b12523a121a0de31051291fa1`.
- Recovery entry verification found local `HEAD` and `origin/issue/i7` already at `0263db36d2e52b86f34a24559b28d50544a8ad0e`, rather than the supplied pre-recovery `023e3e842ca2b7db6a1f42fb83add0b157fb657c`. `git diff` was empty; the named `app/actors.py` and `app/tests/test_issue7_contract.py` changes were already delivered in `cf74c87a5958be87af06c0524154a94198cc3d2d`, and the prior receipt follow-up was already in `0263db3`. No reset, clean, discard, stash, overwrite, merge, or rebase was performed. All existing untracked diagnostic, prompt, log, and completion files were preserved.
- The existing R9 source is correct as-is: `resolve_lifecycle_jobs()` captures the gateway generation with `_provider_binding_snapshot()` and dispatches DM through `_dispatch_real_gateway()`. That helper rechecks gateway identity, generation, closing/closed/retired state, and increments the active-dispatch count under `_worker_lock` before `gateway.dm()`. Provider retirement increments the generation before clearing ownership, so a concurrent close rejects the lifecycle call with existing `ACTOR_EXECUTION_CANCELLED` semantics before retired DM I/O; no cleanup-pending state is created for a dispatch that never started.
- The focused fake/redacted race remains deterministic: it pauses after lifecycle preparation, starts close, waits for the gateway retirement marker, then releases the lifecycle caller and proves that no DM call reaches the retired gateway while close completes and cleanup returns to false.
- No application or test rewrite was necessary during recovery; the already-delivered source/test candidate was validated without changing prior I7/I3 behavior. No credential, token, cookie, private log, database, live/paid provider, network service, model, browser, device, or CI call was made.

R9 recovery permitted checks and exits
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -q app.tests.test_issue7_contract.ProviderRoutingTests.test_lifecycle_gateway_capture_after_close_fails_before_retired_dm_dispatch` repeated 25 times — exit 0 on every repetition; 25 passed, 0 failed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 36 fake/redacted Issue #7 contract tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/actors.py app/provider_adapter.py app/tests/test_issue7_contract.py app/actor_execution.py app/redaction.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/product_cli.py && node --check app/web/settings.js && node --check app/pi_worker.mjs` — exit 0.
- `git diff --check` — exit 0.
- No self-review, independent review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed; review remains `not-started`.

R10 constrained fix and validation
- Stage: `i7-fix-r10-20261129`; child session: `local-d1561fe7d1678c518fa7007798f0dd765499bf86d9195cf807b6a37a685103c8`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i7`, `issue/i7`, `90ae0d996ee54a4a3f8a5fa49a0cf48a92393892`; required review base `d982ac578113fc9bb74dbdd6422db5831068d5a2` is an ancestor.
- Preserved the existing linked worktree and every pre-existing untracked worker prompt, log, and completion JSON. No reset, clean, discard, stash, overwrite, merge, or rebase was performed.
- `_dispatch_real_gateway()` now resolves and admits the captured role/DM method under the host ownership fence before provider I/O. A concurrent close cannot close a gateway while a delayed descriptor is still before the call boundary; a dispatch captured after retirement still fails closed.
- `ProviderRouter._dispatch()` now owns a pre-invocation lease. Retirement remains non-blocking, but adapter close is deferred while a captured role/DM call is delayed before invocation; hung in-flight adapters remain retryable pending cleanup.
- Lifecycle cancellation uses the router's resource ownership when the production adapter delegates the same gateway. `RealProviderAdapter.close()` is idempotent, so `_cancel_lifecycle()` and router cleanup close the production gateway once while preserving unrelated adapter cleanup order and retryability.
- Direct in-flight dispatch cleanup records successful gateway close, removes the pending owner when the last captured call exits, refreshes `cleanup_pending`, and permits the host to become closed without a second gateway close.
- Added focused fake/redacted regressions at the actual role/DM boundary for direct gateway and ProviderRouter dispatch, lifecycle single-close ownership, and successful post-close pending cleanup. Prior I7/I3 routing, cancellation, retry, journal, redaction, pause, and heartbeat surfaces were not otherwise changed.
- Intended source/tests/docs: `app/actors.py`, `app/provider_adapter.py`, `app/tests/test_issue7_contract.py`, `WORKER-RECEIPT.md`, and `memory-graph.md`.
- No credential, token, cookie, private log, database, live/paid provider, network, model, browser, device, or CI call was made.

R10 permitted checks and exits
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 41 fake/redacted Issue #7 contract tests passed.
- The five new provider-boundary/lifecycle regressions were repeated together 25 times — exit 0 on every repetition; 125 test cases passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract app.tests.test_real_provider967.BindingTests app.tests.test_real_provider967.SettingsTests app.tests.test_real_provider967.GatewayTests app.tests.test_real_lifecycle967.LifecycleTests` — exit 0; 59 synthetic provider/lifecycle/Issue #7 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/actors.py app/provider_adapter.py app/tests/test_issue7_contract.py app/actor_execution.py app/redaction.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/product_cli.py` — exit 0.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs && node app/tests/test_settings992.cjs` — exit 0; 13 VM/fakeDOM settings tests passed.
- `git diff --check` — exit 0.
- No self-review, independent review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed; review remains `not-started`.

R10 delivery readback
- Source/tests/docs commit: `0163c8b7e3ea52c913f88ef407f528216bc098e9`.
- `git push origin issue/i7` — exit 0; `git ls-remote origin refs/heads/issue/i7` read back exact source-delivery head `0163c8b7e3ea52c913f88ef407f528216bc098e9`.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json url,state,baseRefName,baseRefOid,headRefName,headRefOid` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, state `OPEN`, base `main` / `d982ac578113fc9bb74dbdd6422db5831068d5a2`, head `issue/i7` / `0163c8b7e3ea52c913f88ef407f528216bc098e9`.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; R10 delivery comment URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11#issuecomment-7263718344`.
- `gh api repos/HKLHaoBin/civilization-theatre/issues/comments/7263718344` — exit 0; exact R10 comment body and URL were read back.
- This receipt update is documentation-only and follows the verified source push and PR delivery note. The final remote head after this receipt update must be read back separately and bound only in `.worker-stage-i7-fix-r10.json`; review remains `not-started` and no merge was performed.

R7 replacement scope and implementation
- Stage: `i7-fix-r7-20261129`; child session: `local-04d09385341eb995aa580e04e089a3f06290fcecfb12a1ab0281eef1491d40a3`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i7`, `issue/i7`, local `f5494957cc7cd2070a70b6d111d03b8a9ccc6fa0`; required current base `d982ac578113fc9bb74dbdd6422db5831068d5a2` is an ancestor.
- Preserved the existing linked worktree and all pre-existing untracked worker prompts, logs, and completion JSON files. No main merge/rebase or other worktree change was performed.
- Finding 1: provider ownership retirement now marks the bound ProviderRouter retired under the worker lock before teardown. Router role/DM dispatch is serialized with router close and checks the retired/closed guard before invoking a real or scripted adapter; a captured late route fails with `PROVIDER_ROUTER_CLOSED` without reaching the adapter.
- Finding 2: `close()` refreshes the complete cleanup state and marks `_closed` only when provider, worker, lease, and pending-thread cleanup are all clear. Lease obligations and live provider threads remain retained so a later close retries them instead of becoming permanently closed.
- Focused fake/redacted regressions cover late router dispatch after close, transient lease-release retry, and pending provider-thread retry.
- Intended source/tests/docs: `app/actors.py`, `app/provider_adapter.py`, `app/tests/test_issue7_contract.py`, `WORKER-RECEIPT.md`, and `memory-graph.md`.
- No credential, token, cookie, private log, database, live/paid provider, network, model, browser, device, or CI call was made.

R7 permitted checks and exits
- Before the fix, the three new regressions produced two failures and one setup error against the entry candidate, covering the reviewed late-dispatch and cleanup-pending paths.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract.ProviderRoutingTests.test_router_capture_after_close_fails_before_adapter_dispatch app.tests.test_issue7_contract.ProviderRoutingTests.test_close_retries_transient_lease_cleanup_before_marking_closed app.tests.test_issue7_contract.ProviderRoutingTests.test_close_retries_pending_provider_thread_before_marking_closed` — exit 0; 3 focused regressions passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 33 fake/redacted Issue #7 contract tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/actors.py app/provider_adapter.py app/tests/test_issue7_contract.py app/actor_execution.py app/redaction.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/product_cli.py` — exit 0.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs && node app/tests/test_settings992.cjs` — exit 0; 13 VM/fakeDOM contract tests passed.
- `git diff --check` — exit 0.
- I3 source surfaces were not modified by this R7 change; no I3 runtime/database check was run because the stage forbids database calls.

R7 delivery readback
- Source/tests/docs commit: `1ec2c15ad73dcc58bfbd253b25bf712c24c2c994`.
- `git push origin issue/i7` — exit 0; `git ls-remote origin refs/heads/issue/i7` read back exact remote head `1ec2c15ad73dcc58bfbd253b25bf712c24c2c994`.
- `gh pr comment 11 --repo HKLHaoBin/civilization-theatre ...` — exit 0; delivery comment URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11#issuecomment-7259944854`; the exact comment body and API readback were verified.
- `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json url,state,baseRefName,baseRefOid,headRefName,headRefOid` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, state `OPEN`, base `main` / `d982ac578113fc9bb74dbdd6422db5831068d5a2`, head `issue/i7` / `1ec2c15ad73dcc58bfbd253b25bf712c24c2c994`.
- No review, self-review, merge, CI, release, device, browser, live provider, account, billing, or product acceptance was run or claimed.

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

R6 replacement scope and implementation
- Stage: `i7-fix-r6-r2-20261129`; child session: `local-80bcaf32713ca19f0be824feadf44d069d9cbc13ecd35dd4eb0f3a10edd48e02`.
- Entry root/branch and both local/remote head were verified as `D:/Dev/src/civilization-theatre-workers/i7`, `issue/i7`, and `c9f529261757c811c57979dfa56599725aefd6a9`. Read `WORKER-HANDOFF.md`, this receipt, and `pr11-review-findings-r6.md` before edits. The earlier R6 stage is not represented as delivered.
- Preserved all existing untracked worker prompts, logs, and prior completion JSON. No other worktree was modified and no main merge/rebase was performed.
- Finding 1: `_request()` and worker startup reject a closing/closed host or retired provider ownership. Route capture and ownership retirement use the same worker lock. Shutdown uses only an already-captured worker, preserving graceful scripted shutdown without reopening admission or starting Pi.
- Finding 2: provider cleanup retains the exact failed router/gateway owner, keeps `cleanup_pending` visible through lease/thread refreshes, and does not mark the host closed until provider/worker cleanup succeeds. Failed worker termination retains the original process reference. Retrying cleanup calls only failed adapters/resources, not successful siblings.
- Finding 3: direct `_stop()` retires bound ownership before cleanup and is serialized with other stop/close calls. `ProviderRouter.close()` tracks pending adapters and becomes idempotent after success. Both direct stop/close and actual `act()` failure/close regressions cover no double-close; original exception identity and cleanup-error type notes are preserved.
- Finding 4: a missing journal has size zero for the append check; the first encoded event must fit `max_bytes` before any file/directory write. Exact-fit append, duplicate replay, subsequent bounds, and conflicting replay remain covered.
- Intended source/tests: `app/actors.py`, `app/provider_adapter.py`, `app/usage_accounting.py`, `app/tests/test_issue7_contract.py`. Documentation: this receipt, `ISSUE7-REAL-SERVICE.md`, and the Issue #7 section of `memory-graph.md`.

R6 replacement permitted checks
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v app.tests.test_issue7_contract` — exit 0; 30 fake/redacted contracts passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 C:/Users/We3q/AppData/Local/hermes/cache/scratch/i7-r6-r2-contract-checks.py` — exit 0. This disposable control harness loaded the baseline's source definitions in memory, exercised all four new regression methods against `c9f529261757c811c57979dfa56599725aefd6a9`, and observed the expected four failing methods (six assertion/subtest failures, zero fixture errors). It then restored the actual candidate definitions: 53 selected contracts passed, followed by 50 deterministic shutdown-race repetitions passed. SQLite connects, sockets, child-process creation, native Credential Manager construction, and the default credential factory were blocked during these test runs.
- The 53-contract selection is `app.tests.test_issue7_contract app.tests.test_real_provider967.BindingTests app.tests.test_real_provider967.SettingsTests app.tests.test_real_provider967.GatewayTests app.tests.test_real_lifecycle967.LifecycleTests app.tests.test_siwc1008_settings`. The owned-world integration class and other database/runtime suites were not selected.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile app/actors.py app/provider_adapter.py app/usage_accounting.py app/tests/test_issue7_contract.py app/redaction.py app/credential_adapter.py app/real_settings.py app/real_provider.py app/product_cli.py` — exit 0.
- `node --check app/web/settings.js && node --check app/pi_worker.mjs && node app/tests/test_settings992.cjs` — exit 0; 13 VM/fakeDOM tests passed, zero failed/skipped.
- `git diff --check` — exit 0 after restoring `app/actors.py` to the repository's LF serialization; source text was unchanged by that line-ending correction.
- No real credential values, auth/config secret files, private logs, or databases were read. No provider/model/paid/network/browser/device/database acceptance call was made. GitHub/Git transport is limited to the explicitly requested PR delivery.
- No self-review, independent review, merge, CI, release, Pi SDK execution, or product acceptance was performed. Prior real-service and end-to-end blockers remain unchanged.

R6 replacement delivery state
- Source/tests/documentation commit: `b385059520a43836458103d924803be54f3d8a34`; contains only the seven intended files listed above.
- `git push origin issue/i7` — exit 0. `git ls-remote origin refs/heads/issue/i7` and `gh pr view 11 --repo HKLHaoBin/civilization-theatre --json url,state,baseRefName,baseRefOid,headRefName,headRefOid` read back the same exact head `b385059520a43836458103d924803be54f3d8a34`, URL `https://github.com/HKLHaoBin/civilization-theatre/pull/11`, state `OPEN`, head `issue/i7`, and unchanged base `main` / `9179892d86d6344615e79c684d28ab6949ffa34c`.
- The exact-base two-dot name/status/stat diff was checked after commit; no base file was deleted. AST comparison verified the 21 non-target ActorHost methods remained identical to the entry candidate; only admission, ownership, stop/close, and pending-state paths changed.
- All 22 pre-existing untracked worker files were preserved and excluded from the commit. The required R6 replacement completion JSON was still absent before delivery verification.
- This final receipt update is documentation-only and follows the verified source push. Its final remote/PR head must be read back again, the R6 delivery note posted/read back, and only then may `.worker-stage-i7-fix-r6-r2.json` bind the exact final head. The final head is intentionally not self-referentially embedded in its own commit.
- Review remains `not-started`; no merge, CI, artifact, device, real provider, or product acceptance is asserted.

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


--- Merged main receipt (I3 integration) ---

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
