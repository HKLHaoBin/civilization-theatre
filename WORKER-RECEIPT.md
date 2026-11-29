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
