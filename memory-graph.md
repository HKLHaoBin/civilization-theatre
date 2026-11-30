# Issue 8 source-candidate continuity

Worktree: D:/Dev/src/civilization-theatre-workers/i8
Branch: issue/i8
Repository: HKLHaoBin/civilization-theatre
Baseline: 3126c4544a33a5561e7785be94a3f699f388a14e, generation 1446, 158 manifest members.
Original manifest LF SHA-256: 248b31fd3402673e2fed83ec3b6c8ef5c71c3f96c13706d05c6310978e308150.

This graph describes only this isolated contributor worktree. Historical project evidence and other worktrees are not inputs to this task and are not modified.

Source/distribution boundary

- distribution/source-inventory.json maps the baseline source, license, dependencies and distribution decisions; distribution/distribution-manifest.1446.json binds the clean candidate.
- The allowlist is five Python source files and one generated CANDIDATE.md; it is not a product runtime or complete world/data/attestation set.
- Geography and all thirteen geography-derived scenario JSON are excluded pending redistribution-rights review, as are runtime/credential/network/test/verifier surfaces.
- The recorded upstream LICENSE digest differs from the observed public raw digest; exact snapshot licensing remains unresolved and this is not license clearance.
- Publication remains blocked pending project authorization, external-reuse review and unresolved/excluded optional dependency/runtime surfaces.
- distribution/build_candidate.py rebuilds and verifies offline. distribution/check_static.py exercises in-memory checkout/manifest/path/secret checks without product imports, databases or fixture writes.
- WORKER-RECEIPT.md is the delivery evidence/readback, not CI, device, browser, model, runtime-isolation or release acceptance.

Source/license disposition of this graph: Issue-8-authored documentation; no license grant asserted; publication requires maintainer authorization. Dependency disposition: plain documentation, no runtime dependency. This graph is not part of the clean candidate payload.

## Active Issue 7 contributor stage

- Worktree: `D:/Dev/src/civilization-theatre-workers/i7`; branch: `issue/i7`.
- Base: `9179892d86d6344615e79c684d28ab6949ffa34c`, the exact latest `origin/main` base supplied by the handoff.
- Scope: independent role/DM service routing, opaque credential adapters, the real/Pi seam, bounded retry and usage accounting, redaction, fail-closed pause contracts, and fake-fixture static/contract checks.
- Real provider, credential-manager, account, billing, browser, device, database, and product acceptance remain unverified; no live service call is evidence for this stage.
- R6 replacement `i7-fix-r6-r2-20261129` is bounded to the four findings at entry head `c9f529261757c811c57979dfa56599725aefd6a9`: closing/retired-owner admission, retryable pending cleanup, direct-stop/router idempotency, and first-append journal bounds. Fake contracts cover the actual Attempt.call race and act-failure unwind, original cleanup-error semantics, and graceful existing-worker close. Source/test checks passed; delivery identities belong to `WORKER-RECEIPT.md` and the required completion JSON, not an assumption of independent review or live acceptance.
- R7 replacement `i7-fix-r7-20261129` is bounded to the two final integration findings at local entry head `f5494957cc7cd2070a70b6d111d03b8a9ccc6fa0` over required base `d982ac578113fc9bb74dbdd6422db5831068d5a2`: retired-router dispatch fencing and retryable lease/provider-thread cleanup. Fake/redacted contracts cover captured late dispatch, transient lease retry, and live provider-thread retry. Delivery identities belong to `WORKER-RECEIPT.md` and the required completion JSON; review and live acceptance remain unverified.
- R8 replacement `i7-fix-r8-20261129` is bounded to the two provider-shutdown races at entry head `0f9e9d43583a6ac84911ef471c7cdc708b1b2ef2` over base `d982ac578113fc9bb74dbdd6422db5831068d5a2`: direct real-gateway generation fencing and ProviderRouter retirement without holding `_close_lock` across provider calls. Fake/redacted contracts cover late direct role/DM dispatch and blocked provider cancellation with retryable pending cleanup. Delivery identities belong to `WORKER-RECEIPT.md` and the required completion JSON; review and live acceptance remain unverified.
- R9 replacement `i7-fix-r9-20261129` is bounded to the remaining lifecycle direct-DM dispatch race at entry head `023e3e842ca2b7db6a1f42fb83add0b157fb657c` over base `d982ac578113fc9bb74dbdd6422db5831068d5a2`: lifecycle dispatch captures the provider generation and uses the existing direct gateway ownership fence before DM I/O. A fake/redacted lifecycle-close race proves a retired gateway receives no DM call; delivery identities belong to `WORKER-RECEIPT.md` and the required completion JSON, while review and live acceptance remain unverified.
- R10 constrained fix `i7-fix-r10-20261129` starts at entry head `90ae0d996ee54a4a3f8a5fa49a0cf48a92393892` over base `d982ac578113fc9bb74dbdd6422db5831068d5a2`: direct gateway role/DM dispatch now protects the actual method-boundary admission, ProviderRouter defers adapter cleanup for captured calls delayed before invocation while retaining non-blocking hung-call cancellation, lifecycle cancellation and router cleanup share explicit real-gateway ownership/idempotence, and successful in-flight direct cleanup clears pending bookkeeping. Fake/redacted boundary and teardown regressions cover direct role/DM, router role/DM, lifecycle single-close, and post-close pending cleanup; live acceptance and independent review remain unverified.
