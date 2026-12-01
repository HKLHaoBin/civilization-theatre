# Issue #4 constrained fix/re-review R15

- Stage: `i4-fix-r15-20261202`; child session: `local-d27e8759643d906fe02ce2dc14f238b8391bb0fc5f1318565ed5d27c48742f56`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `2babc26f152aaae43c00ca873e64dd29b48ae7fc`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` remains the requested base and is an ancestor. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the canonical writer/archive place-reference contract in `app/replay_archive.py`: writer archives with `world_constants.geography` now admit neighbor `to` IDs from the immutable writer geography registry even when those IDs are outside the projected `state['places']`; the registry digest, shape, local-place subset, and all neighbor targets remain validated, while archives without that registry retain the prior local-ID safety rule.
- Added `ReplayAdmissionContractTests.test_default_writer_archive_with_canonical_neighbor_refs_replays`, which calls the real default `WorldStore.initialize()`, copies its writer-produced `world.sqlite` into a manifest archive, admits it through `make_replay_server`, and reads the replay snapshot. The entry-candidate control reproduction failed normal writer archive admission with `INCOMPATIBLE_ARCHIVE` before this fix.
- Focused post-fix regression: 2 tests passed, including the writer archive replay and strict/legacy unknown-neighbor/edge rejection. `app.tests.test_issue4_replay_contract` passed 42 tests. `app.tests.test_server app.tests.test_web_assets` passed 12 tests. The frontend card-validation regression passed 3 checks.
- Permitted static checks passed: `py_compile` for replay/archive/replay/server/world/adjudicator and the Issue #4 contract test, Node syntax checks for `app/web/app.js` and `app/web/settings.js`, and `git diff --check`.
- Previous replay/archive/CLI/frontend/immutability/digest/WAL/SHM/CAS/no-write/1488 supervisor contracts, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and unrelated files remain untouched. Intended source/tests/docs files for this stage: `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and `WORKER-RECEIPT.md`.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified. No self-review or merge was performed; review remains `not-started`.
- Source/tests/receipt delivery commit: `790437fa017e88e521829184bbc34420a146209f`; it contains only `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt entry for R15.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact remote head `790437fa017e88e521829184bbc34420a146209f`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7327212276`; the exact R15 delivery body and URL were read back through the GitHub API.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `790437fa017e88e521829184bbc34420a146209f`.
- This receipt follow-up is documentation-only after the verified source/tests push and PR update. Its final receipt commit and exact remote head will be verified before the completion relay is written; review remains `not-started` and no merge was performed.

# Issue #4 constrained fix/re-review R14

- Stage: `i4-fix-r14-20261202`; child session: `local-4e22ba41526dd2f95641f268118db04315ddd17530d1842492f50832a8c5cddc`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `96bee05807ae1f148387c2806f0628961bca6f3c`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` remains the requested base and is an ancestor. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied economy history/schema/number-boundary gaps in `app/replay_archive.py`: economy `units` and per-place `materials` resource-key schemas must remain stable across all admitted snapshots before trace-table validation; material and reserved-input quantities now require the producer's exact non-negative integer range `0..2**63-1`, rejecting finite floats such as `1e308` and oversized integers as stable `INCOMPATIBLE_ARCHIVE` before readiness.
- Added focused redacted regressions in `app/tests/test_issue4_replay_contract.py` for later resource-key addition/removal with committed trace rows and for huge-float/above-maximum material and reserved-input values across strict and legacy manifests.
- Entry control run reproduced the supplied gaps: the two new methods exited 1 with 12 expected assertion failures before the source fix; the post-fix focused run passed both methods and all 12 subtests.
- Permitted checks after the fix: `app.tests.test_issue4_replay_contract` passed 41 tests; `app.tests.test_server app.tests.test_web_assets` passed 12 tests; the frontend card-validation regression passed 3 checks; `py_compile` for the replay/archive/server/world/adjudicator/source-test files, Node syntax checks for `app/web/app.js` and `app/web/settings.js`, and `git diff --check` exited 0.
- The candidate source/test diff contains only `app/replay_archive.py` and `app/tests/test_issue4_replay_contract.py` before this receipt update. Previous replay/archive/CLI/frontend/immutability/digest/WAL/SHM/CAS/no-write/1488 supervisor contracts, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and unrelated files remain untouched.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified. No self-review or merge was performed; review remains `not-started`.
- Intended source/tests/docs files for this stage: `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and `WORKER-RECEIPT.md`.
- Source/tests/receipt delivery commit: `98cd20697012c18a505f37f196ec3df2b58d174a`; it contains only `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt for the R14 source stage.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact source-delivery head `98cd20697012c18a505f37f196ec3df2b58d174a`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7325751528`; the exact R14 delivery body and URL were read back through the GitHub API.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `98cd20697012c18a505f37f196ec3df2b58d174a`.
- This receipt follow-up is documentation-only after the verified source/tests push and PR update. Its final receipt commit and exact remote head will be verified before the completion relay; review remains `not-started` and no merge was performed.

# Issue #4 constrained fix/re-review R13

- Stage: `i4-fix-r13-20261202`; child session: `local-10afc3444c7827fe4bbdefd0256d977b30ec8339ff1be7dc1b6139bb469ae590`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `6d3b74cff3abce39fe04bff9110abede5d64baaa`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied economy schema gap in `app/replay_archive.py`: optional economy state now validates the `units`, `materials`, and `tasks` collections plus every field consumed by committed `Adjudicator.trace` timeline rendering before strict or legacy archive readiness. Malformed economy data now refuses with stable `INCOMPATIBLE_ARCHIVE` rather than reaching `/api/state` rendering.
- Added focused redacted regressions in `app/tests/test_issue4_replay_contract.py` for malformed units, materials, and tasks with committed trace tables across strict and legacy manifests.
- Entry control run reproduced the supplied gap: the six strict/legacy malformed-economy cases admitted the archive before the fix; the focused test exited 1 with six expected assertion failures.
- Permitted checks after the fix: the focused economy regression passed 1 method with 6 subtests; `app.tests.test_issue4_replay_contract` passed 39 tests; `app.tests.test_server` passed 10 tests; `app.tests.test_web_assets` passed 2 tests; the frontend card-validation regression passed 3 checks; `py_compile`, Node syntax checks, and `git diff --check` exited 0.
- The candidate diff contains only `app/replay_archive.py` and `app/tests/test_issue4_replay_contract.py` before this receipt update. Previous replay/archive/CLI/frontend/immutability/digest/WAL/SHM/CAS/no-write/1488 supervisor contracts, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and unrelated files remain untouched.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified. No self-review or merge was performed; review remains `not-started`.
- Intended source/tests/docs files for this stage: `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt.
- Source/tests/receipt delivery commit: `dedd69a9e4d4b55b1e06b4ffeb2dc3f07a38b546`; it contains only `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt for the R13 source stage.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact source-delivery head `dedd69a9e4d4b55b1e06b4ffeb2dc3f07a38b546`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7324483181`; the exact R13 delivery body and URL were read back through the GitHub API.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `dedd69a9e4d4b55b1e06b4ffeb2dc3f07a38b546`.
- This receipt follow-up is documentation-only after the verified source/tests push and PR update. Its final receipt commit, exact remote head, and final PR readback will be verified before the completion relay is written; review remains `not-started` and no merge was performed.

# Issue #4 constrained fix/re-review R12

- Stage: `i4-fix-r12-20261202`; child session: `local-83b0b37543a62e02935e258cb279d855c6ee427d428541c11be9c582cecbc6d9`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `bdb0123c59c021811ea199b60c64795e9ad8a766`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied archive-admission gaps in `app/replay_archive.py`: arbitrary-size JSON integers now fail finite-number validation as stable `INCOMPATIBLE_ARCHIVE` instead of leaking `OverflowError`; every edge endpoint and string/object neighbor reference must belong to the admitted place-ID set before readiness.
- Added focused redacted regressions in `app/tests/test_issue4_replay_contract.py` for strict and legacy arbitrary-size population values plus unknown neighbor and edge endpoints in both supported topology shapes.
- Entry control run reproduced the two supplied gaps: `10**1000` leaked `OverflowError`, and unknown neighbor/edge place IDs were admitted.
- Preserved all previous replay/archive/CLI/frontend/immutability/digest/WAL/SHM/CAS/no-write/1488 supervisor contracts, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and no unrelated deletions.
- Permitted checks: the two focused regression methods passed; `app.tests.test_issue4_replay_contract` passed 38 tests; `app.tests.test_server` passed 10 tests; `app.tests.test_web_assets` passed 2 tests; the frontend card-validation regression passed 3 checks; `py_compile`, Node syntax checks, and `git diff --check` exited 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified. No self-review or merge was performed; review remains `not-started`.
- Intended source/tests/docs files for this stage: `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt.
- Source/tests/receipt delivery commit: `727a66eedbc3445c97c6eeca50786865a0caf14b`; it contains only `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt for the R12 stage.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact source-delivery head `727a66eedbc3445c97c6eeca50786865a0caf14b`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7323077048`; the exact R12 delivery body and URL were read back through the GitHub API.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `727a66eedbc3445c97c6eeca50786865a0caf14b`.
- This receipt follow-up is documentation-only after the verified source/tests push and PR update. Its final receipt commit, exact remote head, and final PR readback will be verified before the completion relay is written; review remains `not-started` and no merge was performed.

# Issue #4 constrained fix/re-review R11

- Stage: `i4-fix-r11-20261202`; child session: `local-cb5f5ced1506bfbfe80d7bcd0c9ad66726c64538047de50cfcf2342feeb20224`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `204c26a067b3703217bc8eaf622afee96b0054ad`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied producer/receipt history gaps in `app/replay_archive.py`: every visible decision now requires `base_revision <= visible_from`, including decisions with no commit row, so an impossible future-base decision is refused before replay readiness and cannot reach `/api/state`; committed trace receipts now require exact producer terminal status `committed` in addition to the existing identity and effect-shape checks.
- Added focused redacted regressions in `app/tests/test_issue4_replay_contract.py` for an uncommitted future-base decision and missing, bogus, or non-terminal committed receipt statuses. Existing valid committed trace coverage remains readable.
- Preserved all previous replay/archive/CLI/frontend/immutability/digest/WAL/SHM/CAS/no-write/1488 supervisor contracts, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and no unrelated deletions.
- Permitted checks: the two new focused regressions passed; `app.tests.test_issue4_replay_contract` passed 36 tests; `app.tests.test_server app.tests.test_web_assets` passed 12 tests; the frontend card-validation regression passed 3 checks; `py_compile` for the replay/server/world/source-test files exited 0; Node syntax checks for `app/web/app.js` and `app/web/settings.js` exited 0; `git diff --check` exited 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified. No self-review or merge was performed; review remains `not-started`.
- Intended source/tests/docs files for this stage: `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt.
- Source/tests/receipt delivery commit: `e9978c71efed262507d21fdae43ac7c6bacf97f9`.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact source-delivery head `e9978c71efed262507d21fdae43ac7c6bacf97f9`.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `e9978c71efed262507d21fdae43ac7c6bacf97f9`.
- The final receipt follow-up is documentation-only after this verified source/tests push. Its final remote head and PR update/readback will be verified before the completion relay is written; review remains `not-started` and no merge was performed.

# Issue #4 constrained fix/re-review R10

- Stage: `i4-fix-r10-20261202`; child session: `local-f13132c3e90e1f99048ff7664cb37f9322f981aad9db424edcc606b1a5fed93d`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `bddb5466539aee00c3ddb089b3f259ea6699e668`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied crisis inverse/status gaps in `app/replay_archive.py`: private rows whose identity matches a crisis message are validated even without `crisis_message_id`, so scheduled/sent crisis rows cannot be admitted as delivered; response records are joined to their message, responded messages require the matching non-null response, and non-responded messages cannot reference responses.
- Added focused redacted regressions in `app/tests/test_issue4_replay_contract.py` for untagged scheduled/sent private rows, missing and mislinked responded responses, and delivered messages referencing a response. Existing valid delivered inverse coverage remains readable.
- Preserved all prior replay/archive/CLI/frontend/immutability/digest/WAL/SHM/CAS/no-write/1488 supervisor contracts, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and no unrelated deletions.
- Permitted checks: the focused crisis admission test passed 1/1; `app.tests.test_issue4_replay_contract` passed 35 tests; `app.tests.test_server` passed 10 tests; `app.tests.test_web_assets` passed 2 tests; the frontend card-validation regression passed 3 checks; `py_compile`, Node syntax checks, and `git diff --check` exited 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified. No self-review or merge was performed; review remains `not-started`.
- Intended source/tests/docs files for this stage: `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt.
- Source/tests/receipt delivery commit: `269bc28f130835df0ac3b7e7d5ac22f94eb90ca6`; it contains only the three intended files above.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact source-delivery head `269bc28f130835df0ac3b7e7d5ac22f94eb90ca6`.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `269bc28f130835df0ac3b7e7d5ac22f94eb90ca6`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7320817407`; the exact delivery body and URL were read back through the GitHub API.
- This receipt follow-up is documentation-only after the verified source/tests push and PR update. Its final receipt commit, exact remote head, and final PR readback will be verified before the completion relay is written. Review remains `not-started`; no self-review or merge was performed.

# Issue #4 constrained fix/re-review R9

- Stage: `i4-fix-r9-20261202`; child session: `local-69744bfc62548affe21fd971c48b8fa8e0af6853477084ea968dc8aaa3fd2090`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `7c4fe21edc5f4ffa685aea6f78af9b1d55c2d66e`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied archive-history consistency gaps: committed producer decisions now require exact `base_revision + 1 == commit visible_from`, rejecting stale, future, and unrelated later commit anchors; crisis ledger/private-message joins now enforce one inverse row, delivery-permitted statuses, required delivered/responded rows, and no scheduled/sent delivery rendering before readiness.
- Preserved all prior replay/archive/CLI/frontend/immutability/digest/WAL/SHM/CAS/no-write/1488 supervisor contracts, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and no unrelated deletions.
- Added focused redacted regressions in `app/tests/test_issue4_replay_contract.py` for future and stale producer bases, unrelated later commit visibility, missing delivered/responded crisis private rows, and scheduled/sent crisis rows incorrectly rendered as delivered; a valid delivered inverse remains readable.
- Permitted checks: `app.tests.test_issue4_replay_contract` passed 35 tests; `app.tests.test_server` passed 10 tests; `app.tests.test_web_assets` passed 2 tests; the frontend card-validation regression passed 3 checks; `py_compile`, Node syntax checks, and `git diff --check` exited 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified. No self-review or merge was performed; review remains `not-started`.
- Intended source/tests/docs files for this stage: `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt.
- Source/tests/receipt delivery commit: `d12de2839139fc39ae466bdf9e9d99bca026f849`; it contains only the three intended files above.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact source-delivery head `d12de2839139fc39ae466bdf9e9d99bca026f849`.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `d12de2839139fc39ae466bdf9e9d99bca026f849`.
- This receipt-only follow-up is documentation-only after the verified source push; its final remote head and final PR readback will be verified after the follow-up push. Review remains `not-started`; no self-review or merge was performed.

# Issue #4 constrained fix/re-review R8

- Stage: `i4-fix-r8-20261201`; child session: `local-322fe1ced42ed3706e6e9618ff75a86e7006c76ed342bccba6ff36b7802dbe7c`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `5e89a82f2c3c37badd4ba982ad425afc58f67095`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied R8 archive history/state-integrity gaps: due-bearing committed trace effects now require a validated queue in every replay snapshot, producer timelines enforce proposal/decision/commit visibility order and latest decision versions, place IDs and route references remain stable across snapshots, optional crisis ledgers and crisis-tagged private messages are validated before readiness, and military config/state mirrors remain frozen to genesis.
- Preserved previous replay/archive/CLI/frontend/immutability/digest/WAL/SHM/CAS/no-write/1488 supervisor contracts, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and no unrelated deletions.
- Added focused redacted regressions in `app/tests/test_issue4_replay_contract.py` for legacy due-bearing traces without queues, impossible trace visibility/version histories, replaced place IDs, late military activation, malformed crisis messages, and invalid crisis private-message references.
- Permitted checks: all 34 Issue #4 contract methods passed across the route, admission, and forward-card/supervisor selectors; the combined admission rerun hit an environment timeout after 19 completed, then the remaining selectors passed individually. `app.tests.test_server` passed 10 tests; `app.tests.test_web_assets` passed 2 tests; the frontend card-validation regression passed 3 checks; `py_compile`, Node syntax checks, and `git diff --check` exited 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified. No self-review or merge was performed; review remains `not-started`.
- Intended source/tests/docs files for this stage: `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt.
- Source/tests/receipt delivery commit: `149b5d6d0d332090f196bd5af3ec049a6476103a`; it contains only the three intended files above.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact source-delivery head `149b5d6d0d332090f196bd5af3ec049a6476103a`.
- PR delivery readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `149b5d6d0d332090f196bd5af3ec049a6476103a`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7317660106`; the exact delivery body and URL were read back through the GitHub API.
- This receipt follow-up is documentation-only after the verified source push and PR update.
- Final receipt follow-up remains documentation-only; the exact final remote head and PR state are bound in `.worker-stage-i4-fix-r8.json` after the final push/readback.
- Completion relay `.worker-stage-i4-fix-r8.json` is written only after the verified final remote-head/PR readback; review remains `not-started` and no merge was performed.

# Issue #4 constrained fix/re-review R7

- Stage: `i4-fix-r7-20261201`; child session: `local-c72b5cb644326b0b4848bd273975b478c6708b9bc72ede7ea4f72235f29780c8`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `5f9beb066dea39e4052981e2eb6f14c6e388ac53`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor.
- Preserved the existing linked i4-r1 worktree and all pre-existing untracked worker prompts, logs, and relay files. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied R7 archive integrity/semantic gaps: committed trace receipts now require the exact trace identity fields and non-empty `effect.effects`; every persisted queue node has the common trace-consumable identity shape; durable DM proposal/decision/timeline rows must be mutually connected; trace decisions match `Adjudicator.record` cardinalities, exact top-level fields, and item types; and `_config.military` must exactly mirror `state.military.version` and `state.military.rules`.
- Preserved previous replay/archive/CLI/frontend/immutability/digest/WAL/SHM/CAS/no-write/1488 supervisor contracts, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and no unrelated deletions.
- Added focused redacted regressions in `app/tests/test_issue4_replay_contract.py` for missing receipt effect/identity, null and malformed queue entries, disconnected DM intents/timeline rows, decision cardinality/item-shape violations, and contradictory military mirrors.
- Permitted checks: `app.tests.test_issue4_replay_contract` exit 0; 29 tests passed. `app.tests.test_server` exit 0; 10 tests passed. `app.tests.test_web_assets` exit 0; 2 tests passed. Frontend card-validation regression exit 0; 3 checks passed. `py_compile`, Node syntax checks, and `git diff --check` exited 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified.
- Intended source/tests/docs files for this stage: `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt. Source delivery commit, push, PR update, and exact remote readback are recorded below after delivery; review remains `not-started`.
- Source/tests/docs delivery commit: `fcc556719d5cdf502c5064e92168b74cc16d9395`; it contains only `app/replay_archive.py`, `app/tests/test_issue4_replay_contract.py`, and this receipt for the R7 stage.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact source-delivery head `fcc556719d5cdf502c5064e92168b74cc16d9395`.
- PR delivery readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `fcc556719d5cdf502c5064e92168b74cc16d9395`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7313953372`; the exact comment body and URL were read back through the GitHub API.
- This receipt follow-up is documentation-only after the verified source push and PR update. Its final receipt commit and exact remote head will be read back separately before the completion relay is written. Review remains `not-started`; no self-review or merge was performed.

# Issue #4 constrained fix/re-review R6


- Stage: `i4-fix-r6-20261201`; child session: `local-2651621ebc35175b7f75a4d45946a6bfae028112684e1066c33fc5bea8d44be4`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `41fc786b8cbac6fa91a6a006dfbdb00f0b31e5b1`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor.
- Preserved the existing linked i4-r1 worktree and all pre-existing untracked worker prompts, logs, and relay files. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied R6 findings: replay admission now checks route-required `status`/`_config`, validates supplied lifecycle and military observation structures, and validates optional dm_proposals/dm_decisions/dm_timeline schemas, joined rows, decision JSON, and receipt shapes before readiness. Legacy archives use the same required route fields.
- Added focused redacted regressions for missing DM columns/rows, missing `_config`, malformed military state, legacy missing `status`, and a valid trace-table route. Frontend coverage now proves blank and overlong card validation keeps the editor healthy without a POST, while a genuine request failure still uses the generic unhealthy path.
- Preserved post-read digest fencing, WAL/SHM/journal immutability, manifest attestation, strict archive refusal, replay CLI, map/timeline/person routes, forward-only card CAS, no model/provider calls, no world writes, 1488 supervisor compatibility, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and no unrelated deletions.
- Permitted checks: `app.tests.test_issue4_replay_contract` exit 0; 24 tests passed. `app.tests.test_server` exit 0; 10 tests passed. `app.tests.test_web_assets` exit 0; 2 tests passed. Frontend card-validation regression exit 0; 3 checks passed. Node syntax, `py_compile`, and `git diff --check` exited 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified.
- Intended source/tests/docs files for this stage: `app/replay_archive.py`, `app/web/app.js`, `app/tests/test_issue4_replay_contract.py`, `app/tests/test_issue4_frontend.mjs`, and this receipt. Source delivery and PR readback are recorded below after push; review remains `not-started`.
- Source/tests/receipt delivery commit: `b3354f1e006341a29c4dc532a5eb562b2f02f37c`; it contains only the five intended files above.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact source-delivery head `b3354f1e006341a29c4dc532a5eb562b2f02f37c`.
- PR delivery readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `b3354f1e006341a29c4dc532a5eb562b2f02f37c`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7312141995`; the exact body and URL were read back through the GitHub API.
- This receipt follow-up is documentation-only after the verified source push and PR update. Its final receipt commit and exact remote head will be read back separately before the completion relay is written. Review remains `not-started`; no self-review or merge was performed.

# Issue #4 constrained fix/re-review R5

- Stage: `i4-fix-r5-20261201`; child session: `local-cb66e706c6252a3ec6e5ff3825fd59b55b88db403d63e15043dfc38f0f6f20ea`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `90cb9128a8ced7ec0df0d6b8ff71471194cc39c0`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor.
- Preserved the existing linked i4-r1 worktree, all pre-existing untracked worker prompts, logs, and relay files. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied readiness/schema gaps: schema-less legacy archives now share route-required validation, including `time`, public route collections, and deep event/edge structures; strict archives reuse the same route validation. Malformed `events`/`edges` entries are refused before replay readiness.
- Added focused redacted regressions for legacy missing `time`, strict/legacy `events:[null]` and incomplete event entries, and strict/legacy `edges:[null]` and incomplete edge entries.
- Preserved post-read digest fencing, WAL/SHM immutability, manifest attestation, strict archive refusal, replay CLI, map/timeline/person routes, forward-only card CAS, no model/provider calls, no world writes, 1488 supervisor compatibility, merged I2/I5/I6/I7 contracts, frozen G1033/old fixtures, and no unrelated deletions.
- Permitted checks: `app.tests.test_issue4_replay_contract` exit 0; 20 tests passed. `app.tests.test_server` exit 0; 10 tests passed. `app.tests.test_web_assets` exit 0; 2 tests passed. Frontend blank-card regression passed 1/1. Node syntax checks, `py_compile`, and `git diff --check` exited 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified.
- Source/tests delivery commit: `9f4290aed4aba5b7e613e8095d1c67f4123097a3`; it contains only `app/replay_archive.py` and `app/tests/test_issue4_replay_contract.py` for this R5 source stage.
- `git push origin issue/i4-r1` exited 0; `git ls-remote origin refs/heads/issue/i4-r1` read back exact source-delivery head `9f4290aed4aba5b7e613e8095d1c67f4123097a3`.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `9f4290aed4aba5b7e613e8095d1c67f4123097a3`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7309824134`; the exact comment body and URL were read back through the GitHub API.
- This receipt follow-up is documentation-only after the verified source/tests push and PR update. Its final receipt commit and exact remote head must be read back separately before the completion relay is written. Review remains `not-started`; no self-review or merge was performed.

# Issue #4 constrained fix/re-review R4

- Stage: `i4-fix-r4-20261201`; child session: `local-3deb747e5acfb482f573eb5740e67e468ccb5839ac676cce4ffcd889fe740757`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `979d5b02e2ea5e657f09ad106bafd0379f674a1a`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor.
- Preserved the existing linked i4-r1 worktree and all pre-existing untracked worker prompts, logs, and relay files. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied replay integrity/deep-schema findings: replay snapshot/observation reads now revalidate the attested world.sqlite/WAL/SHM state after WorldStore reads and immediately before success responses; private message/observation entries now require their frontend/replay fields and valid types; public countries, places, neighbor structures, and person-linked locations are validated before strict or legacy readiness.
- Added focused redacted regressions for post-read archive changes on `/api/state` and `/api/person`, empty/incomplete private entries in strict and legacy archives, and incomplete person-linked public place data.
- Preserved CLI/archive/server/frontend/1488 supervisor contracts, WAL/SHM/journal immutability, manifest digest attestation, no model/provider calls, no world writes, forward-only card CAS, merged I2/I5/I6/I7 contracts, and frozen G1033/old fixtures.
- Permitted checks: `app.tests.test_issue4_replay_contract` exit 0; 18 tests passed. `app.tests.test_server` exit 0; 10 tests passed. `app.tests.test_web_assets` exit 0; 2 tests passed. Frontend blank-card regression passed 1/1. Node syntax checks, `py_compile`, and `git diff --check` exited 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified.
- Source/tests/receipt delivery commit: `3c1e53c7704b962fd5627c325279512ef6f52fdc`; `git push origin issue/i4-r1` exited 0 and `git ls-remote origin refs/heads/issue/i4-r1` read back the same exact head.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `3c1e53c7704b962fd5627c325279512ef6f52fdc`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7308681584`; the exact comment body and URL were read back through GitHub API.
- This receipt follow-up is documentation-only after the verified source/tests push and PR update. Its final receipt commit and exact remote head must be read back separately before the completion relay is written. Review remains `not-started`; no self-review or merge was performed.

# Issue #4 constrained fix/re-review R3

- Stage: `i4-fix-r3-20261201`; child session: `local-4fcbda38b39c091ca69239788139c2c0ab94112ae2f210b9898dd9407aa2628f`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `e58958e571b57953c82be310f124a5287adab589`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor.
- Preserved the existing linked i4-r1 worktree and all pre-existing untracked worker prompts, logs, and relay files. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the supplied archive schema/deep-structure gaps: strict and legacy admission now require every `WorldStore.observe()` person field (`id`, `name`, `country_id`, `office`, `location`, and `card`) plus exact per-person `_messages`/`_observations` maps; every private entry must be a JSON object before readiness, so replay `.items()`/`.get()` consumers cannot receive malformed list entries.
- Added focused redacted regressions in `app/tests/test_issue4_replay_contract.py` for missing person fields, missing private maps, and malformed private entries across strict and legacy manifests.
- Preserved manifest digest attestation, WAL/SHM/journal immutability, strict refusal, replay CLI, map/timeline/person routes, forward-only card CAS, no model/provider calls, no world writes, 1488 supervisor compatibility, merged I2/I5/I6/I7 contracts, and frozen G1033/old fixtures.
- Permitted checks: Issue #4 contract 14/14, server contract 10/10, web assets 2/2, frontend blank-card regression 1/1; `py_compile`, Node syntax checks, and `git diff --check` all exit 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified.
- Source/tests/receipt delivery commit: `2f87824680535669c39493dd9ddb2da294644357`; `git ls-remote origin refs/heads/issue/i4-r1` read back the same exact head after push.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `2f87824680535669c39493dd9ddb2da294644357`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7306956928`; the exact body was read back through GitHub API.
- This receipt follow-up is documentation-only after the verified source/tests push and PR update. Its final receipt commit and exact remote head must be read back separately before the completion relay is written. Review remains `not-started`; no self-review or merge was performed.

# Issue #4 constrained fix/re-review R2

- Stage: `i4-fix-r2-20261201`; child session: `local-c17ec375df69aaaf0b3cd84e470da4157cb2f2368a7473a43a497d0187be530d`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `f3a42d50590597d7cea438307fa1cd08db38fdb6`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor.
- Preserved the existing clean linked i4-r1 worktree and all pre-existing untracked worker prompts, logs, and relay files. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the two supplied archive-admission findings: final `world.sqlite` bytes must still match the manifest-attested digest after database validation, and legacy four-file manifests now validate every person field consumed by `WorldStore.observe()` (`name`, `country_id`, `office`, and `location`) before readiness.
- Added focused fake/redacted regressions in `app/tests/test_issue4_replay_contract.py` for post-validation world-byte mutation and missing legacy person fields. `assert_unchanged()` retains the manifest-attested digest rather than an unverified post-read digest.
- Preserved WAL/SHM/journal fencing, strict refusal, replay CLI, map/timeline/person routes, forward-only card CAS, no model/provider calls, no world writes, 1488 supervisor compatibility, merged I2/I5/I6/I7 contracts, and frozen G1033/old fixtures.
- Permitted checks: Issue #4 contract 12/12, server contract 10/10, web assets 2/2, frontend blank-card regression 1/1; `py_compile`, Node syntax checks, and `git diff --check` all exit 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified.
- Source/tests/receipt delivery commit: `be336e611dc75b0aea7d0c9f015b970bd2cfa348`; `git ls-remote origin refs/heads/issue/i4-r1` read back the same exact head after push.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `be336e611dc75b0aea7d0c9f015b970bd2cfa348`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7305623738`; the exact body was read back through GitHub API.
- This receipt follow-up is documentation-only after the verified source/tests push and PR update. Its final receipt commit and exact remote head must be read back separately before the completion relay is written. Review remains `not-started`; no self-review or merge was performed.

# Issue #4 constrained fix/re-review R1

- Stage: `i4-fix-r1-20261201`; child session: `local-b979f902e312531620f8c4c563a9c4031a8371fadc951a20ba69b706393a3686`.
- Entry root/branch/head: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`, `80131d99837ad815d750551af696f018b6141027`; required base `93806f7a2065abe283f9e26de663b97129e48b3e` is an ancestor.
- Preserved the clean linked i4-r1 worktree and all pre-existing untracked worker prompts, logs, and implementation relay files. The dirty legacy `D:/Dev/src/civilization-theatre-workers/i4` worktree was not used.
- Fixed only the four supplied review findings: WAL/SHM/journal archive fencing with immutable WAL reads, strict person-field admission before replay startup, mandatory public forward-only card CAS, and visible frontend blank-card validation without an unhandled async rejection.
- Replay CLI argv/module dispatch, readiness/refusal, map/timeline/person routes, no-write replay boundary, 1488 successor supervisor, merged I2/I5/I6/I7 contracts, G1033/old fixtures, and forward-only card semantics remain in scope and were not intentionally redesigned.
- Added focused fake/redacted regressions in `app/tests/test_issue4_replay_contract.py` and `app/tests/test_issue4_frontend.mjs`; the existing server contract double now supplies the required public card base revision.
- Current local checks: Issue #4 contract 10/10, server contract 10/10, web assets 2/2, and frontend blank-card fake-DOM regression 1/1. `py_compile`, Node syntax checks, and `git diff --check` exit 0.
- No model/provider, credential, live service, browser, device, paid, CI, release, or product acceptance call was made. Real browser/product acceptance remains unauthorized and unverified.
- Source/tests/receipt delivery commit: `1b2f92dac0a89c436d1f43c5a8c81187f61b0983`; `git ls-remote origin refs/heads/issue/i4-r1` read back the same exact head after push.
- PR delivery readback at source head: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, state `OPEN`, base `main` / `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` / `1b2f92dac0a89c436d1f43c5a8c81187f61b0983`.
- PR update comment readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17#issuecomment-7304321009`; the exact body was read back through GitHub API.
- This receipt follow-up is documentation-only after the verified source/tests push and PR update. Its final receipt commit and exact remote head must be read back separately before the completion relay is written. Review remains `not-started`; no self-review or merge was performed.

# Issue #4 implementation R1

- Stage: `i4-implementation-r1-20261201`; child session: `local-8008e693549b50ef07b512210c6dd36fab9fea7f290846fea44a0ecda7430b67`.
- Worktree/branch: `D:/Dev/src/civilization-theatre-workers/i4-r1`, `issue/i4-r1`.
- Exact entry base/head: `93806f7a2065abe283f9e26de663b97129e48b3e`; `origin/main` matched this SHA before editing.
- The dirty comparison-only worktree `D:/Dev/src/civilization-theatre-workers/i4` was not read for implementation evidence and was not modified.
- Scope implemented: strict replay archive admission and change detection, literal `python -m app.replay` readiness/bounded shutdown/refusal, read-only map/timeline/person routes, source-pinned browser assets, stale-card revision fencing, deterministic forward-only card validation, and a root-only successor supervisor wrapper around the existing 1488 lifecycle drain.
- Frozen G1033/old fixture source files were not changed.
- Added fake/contract coverage in `app/tests/test_issue4_replay_contract.py`; it uses temporary SQLite fixtures, local HTTP requests, source/DOM assertions, and no browser, model, provider, credential, device, or paid service.
- Source implementation commit: `67fecbca030100ea37dd61a5580d05bbcca97761`.
- Permitted checks: `app.tests.test_issue4_replay_contract` exit 0, 7/7; isolated `app.tests.test_server` exit 0, 10/10; `app.tests.test_web_assets` exit 0, 2/2; and the existing forward-card test exit 0, 1/1.
- A combined rerun once hit the pre-existing storage-budget/socket contention (`EXECUTION_STORAGE_BUSY` plus one HTTP timeout); the same three focused groups passed when rerun independently. This was not treated as product evidence or fixed in Issue #4.
- `python3 -m py_compile app/replay_archive.py app/replay.py app/server.py app/world.py app/tests/test_issue4_replay_contract.py`, `node --check app/web/app.js`, `node --check app/web/settings.js`, and `git diff --check` exited 0.
- A broader pre-existing actor activation regression attempt was not accepted as Issue #4 evidence: it stopped at `EXECUTION_STORAGE_BUSY` during `open_or_recover_window` before the target assertion. No source change was made for that unrelated storage-budget failure.
- The frozen `app.tests.test_readonly_replay` evidence fixture is absent from this clean checkout (`evidence/p11-readonly-replay-v1`); that old fixture suite was not altered or claimed as passed.
- Real browser navigation/request/DOM witness and product acceptance were not authorized and remain explicitly unverified. Live model/provider, credential, device, release, and CI acceptance were not run.
- Source/tests/docs delivery push readback: `git ls-remote origin refs/heads/issue/i4-r1` returned `f2a1f9fe24b7b6eeea0df223d8a9843df87008ee`.
- PR delivery readback: `https://github.com/HKLHaoBin/civilization-theatre/pull/17`, base `main` at `93806f7a2065abe283f9e26de663b97129e48b3e`, head `issue/i4-r1` at `f2a1f9fe24b7b6eeea0df223d8a9843df87008ee`, state `OPEN`, closing reference `#4`.
- Review remains `not-started`; no self-review, independent review, merge, CI, release, device, live provider, account, billing, or real browser/product acceptance was performed.


# Issue #7 worker receipt

R1 integration-only main merge
- Stage: `i7-integrate-main-r1-20261129`; child session: `local-e18010959da315d4e8b60ab9c0f59ebe8d47d0b5360b503760a8e80c6ce2697d`.
- Worktree/branch: `D:/Dev/src/civilization-theatre-workers/i7`, `issue/i7`.
- Integration base verified after `git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main`: `origin/main` = `7783b51ee4415b88ecc8c901a438a6eebbc63c57`.
- Issue #7 head at integration entry: `a09562b7fd20e78d8f8c27b5583c3c0a4da9f6d3`; reviewed base `d982ac578113fc9bb74dbdd6422db5831068d5a2` remains an ancestor.
- Ran `git merge --no-edit origin/main` into `issue/i7`. The only merge conflict was `WORKER-RECEIPT.md`; it was resolved by retaining the complete I7 receipt history together with the incoming I1/I3/I5/I6 receipt history.
- The merged I3 compatibility source/tests, I5 cross-chain source/tests, I6 crisis/succession source/contracts/tests, and all existing I7 provider-lifecycle source/tests remain in the candidate. Every pre-existing untracked worker prompt, log, and completion JSON remains untracked and preserved.
- No reset, clean, force-push, dropped commit, source rewrite to avoid conflict, PR merge, self-review, independent review, CI, release, live provider, account, billing, browser, device, or product acceptance was performed in this integration stage.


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


--- Preserved merged main receipts (I1/I3/I5/I6 integration history) ---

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

R5 constrained fix continuation: i2-fix-r5-20261129

- Restored the complete historical I3 section above without deleting its prior validation, blocker, head, or PR delivery evidence.
- Wrapped malformed UTF-8 persisted snapshot text at the `_lc_root_row()` boundary; cold restore and live mutation now expose stable `WorldError('INVALID_SNAPSHOT', ...)` instead of raw sqlite3.OperationalError.
- Added persisted snapshot-root structure validation before frozen and explicit-scenario checks. `{}`, `[]`, `null`, scalar roots, and incomplete root objects now return `INVALID_SNAPSHOT`.
- Fenced actor heartbeat stop through the final busy re-raise and maintenance failure recording. An `Attempt.finish()` stop racing after the heartbeat check now exits cleanly without recording `EXECUTION_STORAGE_BUSY` as actor failure.
- `app.tests.test_i2_cold_import` — 18 tests passed.
- `app.tests.test_issue3_heartbeat_reopen` — 7 tests passed.
- `app.tests.test_scenario` — 21 tests passed.
- `app.tests.test_world` — 13 tests passed.
- Focused server bounded-step and continuous-horizon selectors — 2 tests passed.
- Focused actor/coordinator heartbeat selectors — 4 tests passed.
- `python3 -B -m py_compile app/world.py app/actor_execution.py app/tests/test_i2_cold_import.py app/tests/test_issue3_heartbeat_reopen.py` — exit 0.
- `git diff --check` — exit 0.
- No credentials, paid/live/model/browser/device/database service, CI, merge, or self-review was used; review status remains not-started.
- Source/test/receipt commit and exact remote head are recorded only after the authorized push and PR readback; no unverified SHA is written here.

R6 constrained fix continuation: i2-fix-r6-20261129

- Preserved the existing `issue/i2` worktree and all prior I2/I3 source, tests,
  receipt history, and untracked relay artifacts.
- Extended the strict persisted-geography restore boundary through the
  `_lc_geo_query(...).fetchone()` for `world_constants.value` and `sha256`.
  Non-busy malformed UTF-8 fetch failures now become stable
  `WorldError('INVALID_SNAPSHOT', ...)` in both cold and live restore; an
  authoritative SQLite busy/locked code remains `EXECUTION_STORAGE_BUSY`.
- Removed exception-text matching for `locked`/`busy` from snapshot-row
  classification. `_lc_root_row()` now uses only the SQLite error code/base
  code, so malformed snapshot text containing `busy` remains
  `INVALID_SNAPSHOT` and cannot enter the storage-busy retry domain.
- Added focused regressions for malformed UTF-8 in persisted geography value
  and digest fields across cold/live restore, plus malformed snapshot text
  containing `busy` across cold/live restore.

R6 local validation

- `app.tests.test_i2_cold_import` — 20 tests passed.
- `app.tests.test_issue3_heartbeat_reopen` — 7 tests passed.
- `app.tests.test_scenario` — 21 tests passed.
- `app.tests.test_world` — 13 tests passed.
- Focused actor/coordinator heartbeat and server bounded-run selectors — 6
  tests passed.
- `python3 -B -m py_compile` for the changed source/test set and preserved
  I2/I3 modules — exit 0.
- `git diff --check` — exit 0.
- No independent review or self-review, merge, CI, product generation, live/
  paid/model/browser/device operation, or external service/database call was
  used for validation.

R6 external delivery

- Source/test/receipt commit and exact remote `issue/i2` head are recorded only
  after the authorized push and PR readback; no unverified SHA is written here.
- PR #16 remains open at https://github.com/HKLHaoBin/civilization-theatre/pull/16
- Review status: not-started; no merge or self-review was performed.

R7 constrained fix continuation: i2-fix-r7-20261129

- Preserved the existing `issue/i2` worktree, required integrated base,
  prior I2/I3 source and tests, complete receipt history, and untracked relay
  artifacts.
- Fixed only the direct no-owner geography restore boundary: the strict
  classification now covers `db.execute(...).fetchone()` for
  `world_constants.value` and `sha256`.
- Malformed UTF-8 fetch failures now map to stable
  `WorldError('INVALID_SNAPSHOT', ...)`; fetch-time SQLite busy/locked
  classification uses the authoritative SQLite error code/base code and does
  not inspect exception text.
- Added a focused `Adjudicator.preview` direct-restore regression covering
  malformed UTF-8 in both persisted geography fields.

R7 local validation

- `app.tests.test_i2_cold_import.I2ColdImportTests.test_adjudicator_preview_direct_restore_classifies_malformed_geography_fetch` — 1 test passed.
- `app.tests.test_i2_cold_import` — 21 tests passed.
- `app.tests.test_scenario` — 21 tests passed.
- `app.tests.test_world` — 13 tests passed.
- `app.tests.test_issue3_heartbeat_reopen` — 7 tests passed.
- `python3 -B -m py_compile` for the changed source/test set and preserved
  I2/I3 modules — exit 0.
- `git diff --check` — exit 0.
- No credentials, paid/live/model/browser/device operation, external database
  service, CI, merge, or self-review was used for validation; review remains
  not-started.

R7 external delivery

- Source/test/receipt commit pushed: `1c4b221e9b82320e4e6428d04375aea3cd1468f9`.
- Remote `issue/i2` read back at that exact head after the authorized push.
- PR #16 remains OPEN at https://github.com/HKLHaoBin/civilization-theatre/pull/16
  with required base `d982ac578113fc9bb74dbdd6422db5831068d5a2`.
- A receipt-only follow-up is required to carry this post-push readback into
  the committed audit history; its final remote head is written to the relay
  JSON only after that push and readback.

R8 constrained fix continuation: i2-fix-r8-20261129

- Preserved the existing `issue/i2` worktree, required integrated base,
  prior I2/I3 source and tests, complete receipt history, and untracked relay
  artifacts.
- Fixed only `_lc_validate_snapshot_root`: legacy v1/P071 roots may omit
  `pathology_sha256` and use `pathology_frozen_at=False` without schema refusal.
- Kept `_check_frozen_pathology` as the identity authority, so a later
  snapshot that tampers with the first snapshot's pathology marker or digest
  remains `FROZEN_PATHOLOGY`, not `INVALID_SNAPSHOT`.
- Added focused I2 cold-restore and first-snapshot tampering regressions, and
  updated the existing P07.1 disease legacy case to use the historical false
  marker.

R8 local validation

- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_i2_cold_import` — exit 0; 23 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_issue3_heartbeat_reopen` — exit 0; 7 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_scenario` — exit 0; 21 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_disease` — exit 0; 14 tests passed.
- `python3 -B -m py_compile app/world.py app/actor_execution.py app/coordinator_maintenance.py app/coordinator_scheduler.py app/scenario.py app/tests/test_i2_cold_import.py app/tests/test_disease.py app/tests/test_issue3_heartbeat_reopen.py app/tests/test_scenario.py` — exit 0.
- `git diff --check` — exit 0.
- No credentials, paid/live/model/browser/device operation, external database
  service, CI, merge, or self-review was used for validation; review remains
  not-started.

R8 external delivery

- Source/test commit pushed: `dccaac7ff2d8ad189cf4a6a3eb6f24909019b04b`.
- Remote `issue/i2` read back at that exact head after the authorized push.
- PR #16 remains OPEN at https://github.com/HKLHaoBin/civilization-theatre/pull/16
  with required base `d982ac578113fc9bb74dbdd6422db5831068d5a2`.
- Verified R8 PR update comment:
  https://github.com/HKLHaoBin/civilization-theatre/pull/16#issuecomment-7269069368
- This receipt-only follow-up carries the post-push readback into the audit
  history; its final remote head is written to the relay JSON only after the
  follow-up push and readback.
- Review status: not-started; no merge or self-review was performed.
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

Issue #2 integration-only worker receipt — integrate current main R1

Stage
- Worktree: D:/Dev/src/civilization-theatre-workers/i2
- Branch: issue/i2
- PR: https://github.com/HKLHaoBin/civilization-theatre/pull/16
- Relay stage: i2-integrate-main-r1-20261129
- Child session: local-a78a1def422739680fffad3ded61c6bb25a5dc1cec05105879600af97dc3ef9a
- Reviewed base: d982ac578113fc9bb74dbdd6422db5831068d5a2
- issue/i2 head before integration: 39c81fd34d0083d30453c6720aea39589ff743b7
- Integration base fetched from origin/main: 47b8ee987a2fc788ab244c877631e4e718e9869c

Integration and conflict resolution
- Verified the requested worktree root, branch, pre-merge head, and untracked worker artifacts before changing tracked files.
- Ran `git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main` — exit 0; origin/main read back as `47b8ee987a2fc788ab244c877631e4e718e9869c`, and origin/issue/i2 read back as `39c81fd34d0083d30453c6720aea39589ff743b7`.
- Ran `git merge --no-edit origin/main` — the merge stopped only for content conflicts in `WORKER-RECEIPT.md`, `app/tests/test_issue3_heartbeat_reopen.py`, and `app/world.py`; the I5/I6/I7 source, tests, scenarios, and contracts auto-merged.
- Resolved `WORKER-RECEIPT.md` by retaining the complete I2 receipt history and the fetched I5/I6/I7 receipt histories; no stage record was dropped.
- Resolved `app/world.py` by retaining I2 live-ledger prepayment in `_public()` while adding the main-side crisis public projection and excluding the redacted crisis overlay from dynamic-state persistence.
- Resolved `app/tests/test_issue3_heartbeat_reopen.py` by retaining the I3 stop sentinel and patch-based race regression, and using the canonical geography source digest so CRLF checkout bytes do not create false SOURCE_DRIFT.
- Preserved the main-side finite 64 MiB production lifecycle cap. The I2 poison/split regressions retain their former 16 MiB bounded fixture through a scoped test-only class-cap patch; production behavior is not reduced.
- Preserved all existing untracked worker prompts, logs, relay JSON files, and acceptance artifacts; no reset, clean, stash, force-push, commit drop, or history rewrite was used.

Validation commands and exits
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_i2_cold_import` — exit 0; 23 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_issue3_heartbeat_reopen` — exit 0; 7 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_scenario` — exit 0; 21 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' python3 -B -m unittest -v app.tests.test_disease` — exit 0; 14 tests passed.
- `python3 -B -m py_compile` for the merged I2/I3/I5/I6/I7 source and focused test modules — exit 0.
- `git diff --cached --check` — exit 0 before the integration receipt append; it is rerun after staging this receipt.

Unverified layers and blockers
- Independent final review remains not-started; this worker did not self-review or merge PR #16.
- No CI, native rebuild, VM, browser, device, release, model, paid, credential, live-service, external database, or destructive operation was run or claimed.
- The merge commit and final remote head are recorded only after commit, push, PR readback, and exact-head verification.

External delivery readback
- Integration merge commit: `fbcd6200419d13a168fbb36f912c4d1e203a508d`, with parents `39c81fd34d0083d30453c6720aea39589ff743b7` and `47b8ee987a2fc788ab244c877631e4e718e9869c`.
- `git push origin issue/i2` — exit 0; remote advanced `39c81fd..fbcd620`.
- `git ls-remote origin refs/heads/issue/i2` — returned `fbcd6200419d13a168fbb36f912c4d1e203a508d`.
- `gh pr view 16 -R HKLHaoBin/civilization-theatre` readback — PR 16 open, base `main` at `47b8ee987a2fc788ab244c877631e4e718e9869c`, head `issue/i2` at `fbcd6200419d13a168fbb36f912c4d1e203a508d`, `mergeable=MERGEABLE`, `mergeStateStatus=CLEAN`, URL `https://github.com/HKLHaoBin/civilization-theatre/pull/16`.
- The branch push updated PR #16 automatically; no body or comment change was needed.
- No merge or self-review was performed. The receipt-only readback commit is pushed separately before the required stage JSON is written.

Issue #2 post-integration schema fix — R9

Stage and preserved candidate
- Relay stage: `i2-fix-r9-20261129`.
- Child session: `local-7aaf34c4f0f663683f66b1aa51108b55bf8cfd2c99510ae3e22f48a543e02120`.
- Worktree/branch: `D:/Dev/src/civilization-theatre-workers/i2`, `issue/i2`.
- Exact entry local and remote head: `12dda04838ce919c2ad3c524a444275326082867`.
- Integrated base remains `47b8ee987a2fc788ab244c877631e4e718e9869c`; its ancestry was checked locally and PR #16 still reports it as the `main` base.
- Read this complete receipt and `C:/Users/We3q/AppData/Local/hermes/cache/scratch/pr16-review-findings-r9.md` before fixing the three supplied findings.
- Preserved the existing linked worktree, complete I1/I2/I3/I5/I6/I7 receipt history, integrated implementation contracts, and all 37 pre-existing untracked worker/acceptance artifacts. No reset, clean, stash, rebase, merge, force-push, history rewrite, or unrelated deletion was performed.

Constrained fixes and regressions
- Rebound only `geography_sha256` in the checked-in `crisis-v1-iron-4/5/6.json` packs from the observed CRLF checkout hash `7557c815c98c41a289745b60267cbbc807a01b2a101b70d402e242c56d3570bd` to the verified canonical-LF source hash `c57b051cd37e8d866418b1b67ec7398c56997843498490676112c004270a687f`. Geography content and `app/data/SOURCES.json` provenance remain unchanged, and production digest verification was not weakened.
- Added actual temporary-world initialization coverage for every checked-in 4/5/6-country crisis pack, including metadata/source-digest agreement and LF/CRLF identity equivalence.
- `_lc_root_json()` now rejects a missing row before the live-owner path indexes or splits it. `_lc_cold1136_existing()` rejects an existing empty snapshots table with stable `INVALID_SNAPSHOT`, rather than falling through into world creation and duplicate-table errors.
- The cold writer records snapshots-table existence inside its original `BEGIN IMMEDIATE` transaction before `CREATE TABLE IF NOT EXISTS`. Only the table created by that transaction may take the existing empty-new-world path; a table created between the outer path probe and writer acquisition remains an invalid existing save. The original quoted root-row fetch, owner cleanup, and native admission/deadline behavior remain in place.
- Added live/cold empty-table regressions with and without an intents table, unchanged-database-byte assertions, and a writer-boundary creation-race regression.
- `_lc_validate_snapshot_root()` permits a missing `pathology_sha256` only when `pathology_frozen_at is False`, the P071 legacy JSON-false marker. Modern integer markers (including 0 and 1) require the digest; other non-legacy marker types remain invalid.
- Retained P071 false-marker restore compatibility. Missing modern digest roots fail with `INVALID_SNAPSHOT`; wrong digest or marker identity against immutable genesis remains `FROZEN_PATHOLOGY`, including the existing submit pre-guard path. Added/updated focused I2 and disease regressions without relaxing rollback or no-operation/no-reservation assertions.
- AST scope verification found changes only in `WorldStore.initialize`, `_lc_validate_snapshot_root`, `_lc_root_json`, and `_lc_cold1136_existing`; no world definition was added or removed. Each crisis pack changed only its geography digest field.

Permitted final local validation
- Commands used `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch'` and `PYTHONDONTWRITEBYTECODE=1`; database coverage was limited to test-created temporary local SQLite fixtures.
- `python3 -B -m unittest -v app.tests.test_i2_cold_import` — final separate run exit 0; 26 tests passed.
- `python3 -B -m unittest -v app.tests.test_issue3_heartbeat_reopen` — exit 0; 7 tests passed.
- `python3 -B -m unittest -v app.tests.test_scenario` — exit 0; 21 tests passed.
- `python3 -B -m unittest -v app.tests.test_disease` — final separate run exit 0; 14 tests passed.
- `python3 -B -m unittest -v app.tests.test_crisis` — exit 0; 13 tests passed, including actual initialization of all three checked-in crisis packs.
- The five final passing suite results total 81 tests; they are separate invocations, not a claimed single combined-suite pass.
- `python3 -B -m py_compile` for the changed source/tests and preserved I2/I3/I5/I6/I7 modules — exit 0. The exact selection was `app/world.py app/actor_execution.py app/coordinator_execution.py app/coordinator_maintenance.py app/coordinator_scheduler.py app/scenario.py app/adjudication.py app/crisis.py app/actors.py app/material_chain.py app/product_cli.py app/server.py app/tests/test_i2_cold_import.py app/tests/test_issue3_heartbeat_reopen.py app/tests/test_scenario.py app/tests/test_disease.py app/tests/test_crisis.py app/tests/test_issue5_i3_compatibility.py app/tests/test_issue5_cross_chain_v1.py app/tests/test_i6_fix_r3.py app/tests/test_i6_fix_r4.py app/tests/test_i6_fix_r5.py app/tests/test_i6_fix_r6.py app/tests/test_issue7_contract.py`.
- `git diff --check` — exit 0.
- Earlier attempts are retained as failed results: I2 and one disease initialization hit the existing `EntryBudget.check()` `EXECUTION_STORAGE_BUSY` boundary; disease characterization also exposed the outdated root missing-digest expectation and then the distinct submit pre-guard ordering. The assertions now distinguish `INVALID_SNAPSHOT` at the root decoder from the unchanged `FROZEN_PATHOLOGY` submit guard. Final separate reruns passed without changing production deadlines, retry policy, ledger limits, or source verification. No failed attempt is counted as a pass.

Intended source/tests/data/receipt delivery
- `app/world.py`
- `app/tests/test_i2_cold_import.py`
- `app/tests/test_disease.py`
- `app/tests/test_crisis.py`
- `app/data/scenarios/crisis-v1-iron-4.json`
- `app/data/scenarios/crisis-v1-iron-5.json`
- `app/data/scenarios/crisis-v1-iron-6.json`
- `WORKER-RECEIPT.md`

Safety, review, and delivery boundary
- No credential, live/paid provider, model, browser, device, external/product/private database, CI, native rebuild, release, or product-acceptance operation was performed. Network transport is limited to the explicitly requested Git/GitHub PR delivery and readback.
- Review remains `not-started`: no self-review, independent review, approval, or merge was performed.
- Existing unrelated acceptance blockers in the preserved receipt history remain unclaimed. This stage verifies only the supplied integration/schema fixes and the permitted focused/static checks.
- PR: `https://github.com/HKLHaoBin/civilization-theatre/pull/16`. Source delivery SHA and remote readback are added only after the authorized commit/push; the exact final remote head belongs in `.worker-stage-i2-fix-r9.json` after final delivery verification.

R9 source delivery readback
- Source/tests/data/receipt commit: `c815311b5b19fa11d2a3a37f39383355f54b9419`; its parent is the exact supplied entry head `12dda04838ce919c2ad3c524a444275326082867`.
- The committed name/status list contains only the eight intended files above, all modified rather than deleted. The complete pre-R9 receipt remains an unchanged prefix and all 37 inherited untracked artifacts remain outside the commit.
- `git push origin issue/i2` — exit 0; remote advanced `12dda04..c815311`.
- `git ls-remote origin refs/heads/issue/i2` — exit 0; exact source-delivery head read back as `c815311b5b19fa11d2a3a37f39383355f54b9419`.
- `gh pr view 16 --repo HKLHaoBin/civilization-theatre --json url,state,baseRefName,baseRefOid,headRefName,headRefOid` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/16`, state `OPEN`, base `main` / `47b8ee987a2fc788ab244c877631e4e718e9869c`, head `issue/i2` / `c815311b5b19fa11d2a3a37f39383355f54b9419`.
- This receipt-only follow-up records the verified source delivery; it makes no source/test/data change after the passing focused checks. The final receipt commit, remote head, PR delivery note, and exact PR URL are read back separately before writing `.worker-stage-i2-fix-r9.json`.
- Review remains `not-started`; no self-review, independent review, approval, merge, CI, release, device, browser, live provider, or model acceptance was performed or claimed.

Issue #2 post-integration digest contract fix — R10

Stage and preserved candidate
- Relay stage: `i2-fix-r10-20261201`.
- Child session: `local-cd3ef1b1303bc7d40d3163114d818fafdd80609b2d8ff5b419b3fd3d169ba4c1`.
- Worktree/branch: `D:/Dev/src/civilization-theatre-workers/i2`, `issue/i2`.
- Exact entry local and remote head: `a2beb039a8597d0bbb5bd0731ff7014a0983ccb1`.
- Integrated base remains `47b8ee987a2fc788ab244c877631e4e718e9869c`; its ancestry was verified locally and PR #16 still reports it as the `main` base.
- Read the complete receipt and `C:/Users/We3q/AppData/Local/hermes/cache/scratch/pr16-review-findings-r10.md` before editing.
- Preserved the existing linked worktree, complete I1/I2/I3/I5/I6/I7 receipt history, integrated contracts, and all pre-existing untracked worker/acceptance artifacts. No reset, clean, stash, rebase, merge, force-push, history rewrite, or unrelated deletion was performed.

Constrained fix and regression coverage
- Updated the direct I5 synthetic scenario builders in `app/tests/test_issue5_cross_chain_v1.py` and the direct I6 synthetic scenario builders in `app/tests/test_i6_fix_r4.py` and `app/tests/test_i6_fix_r5.py` to use the canonical-LF `app.scenario.source_digest` contract.
- Added `CrossChainTests.test_world_initialization_uses_canonical_geography_digest_for_lf_and_crlf`, which initializes the same I5 scenario against temporary LF and CRLF geography sources, asserts equal canonical digests, and proves both worlds initialize successfully.
- Kept `WorldStore.initialize()` as the sole strict source-drift authority. No raw-byte alternate digest, SOURCE_DRIFT bypass, arbitrary accepted digest, production compatibility path, or unrelated production change was added.
- Preserved all I2/I3 and integrated I5/I6/I7 source/test contracts, receipt history, and untracked artifacts.

R10 permitted checks and exits
- Entry control: the two selected I5 initialization selectors exited 1 with 2 `SOURCE_DRIFT` errors; the selected I6 R4/R5 selectors exited 1 with 4 `SOURCE_DRIFT` errors before the fix.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v app.tests.test_issue5_cross_chain_v1.CrossChainTests.test_world_initialization_uses_canonical_geography_digest_for_lf_and_crlf` — exit 0; 1 LF/CRLF initialization regression passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v app.tests.test_issue5_cross_chain_v1` — exit 0; 5 I5 tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v app.tests.test_i6_fix_r4 app.tests.test_i6_fix_r5 app.tests.test_crisis.CrisisTests.test_fresh_four_five_six_country_crisis_worlds_initialize` — exit 0; 6 I6/initialization tests passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v app.tests.test_i2_cold_import.I2ColdImportTests.test_canonical_source_digest_accepts_checkout_line_endings_only app.tests.test_i2_cold_import.I2ColdImportTests.test_source_validation_is_strict_before_digest_and_lone_cr_is_source_drift` — exit 0; 2 canonicalization/source-drift regressions passed.
- `TMPDIR='C:/Users/We3q/AppData/Local/hermes/cache/scratch' PYTHONDONTWRITEBYTECODE=1 python3 -B -m py_compile app/world.py app/scenario.py app/material_chain.py app/tests/test_issue5_cross_chain_v1.py app/tests/test_i6_fix_r4.py app/tests/test_i6_fix_r5.py app/tests/test_crisis.py app/tests/test_i2_cold_import.py` — exit 0.
- `git diff --check` — exit 0.
- No credential, live/paid provider, model, browser, device, external database, CI, release, merge, approval, or self-review operation was performed or claimed. Git/GitHub transport is limited to the explicitly requested branch/PR delivery and readback.

Intended source/tests/receipt delivery
- `app/tests/test_issue5_cross_chain_v1.py`
- `app/tests/test_i6_fix_r4.py`
- `app/tests/test_i6_fix_r5.py`
- `WORKER-RECEIPT.md`
- Source delivery commit, exact remote head, PR update URL, and final receipt follow-up readback are recorded only after the authorized commit/push and exact GitHub readback; no unverified SHA or URL is written here.
- Review remains `not-started`; no self-review, independent review, approval, merge, CI, release, device, browser, live provider, or model acceptance was performed or claimed.

R10 source delivery readback
- Source/tests/receipt delivery commit: `6901d32f8b89ddb75c7574ddc8bece6eaf1320f0`; its parent is the exact supplied entry head `a2beb039a8597d0bbb5bd0731ff7014a0983ccb1`.
- The committed name/status list contains only the four intended files above, all modified rather than deleted; all pre-existing untracked worker/acceptance artifacts remain outside the commit.
- `git push origin issue/i2` — exit 0; remote advanced `a2beb03..6901d32`.
- `git ls-remote origin refs/heads/issue/i2` — exit 0; exact source-delivery head read back as `6901d32f8b89ddb75c7574ddc8bece6eaf1320f0`.
- `gh pr comment 16 --repo HKLHaoBin/civilization-theatre --body-file C:/Users/We3q/AppData/Local/hermes/cache/scratch/pr16-r10-comment.md` — exit 0; R10 delivery comment URL `https://github.com/HKLHaoBin/civilization-theatre/pull/16#issuecomment-7300671542`.
- `gh api repos/HKLHaoBin/civilization-theatre/issues/comments/7300671542` — exit 0; exact R10 comment body and URL were read back.
- `gh pr view 16 --repo HKLHaoBin/civilization-theatre --json url,state,baseRefName,baseRefOid,headRefName,headRefOid` — exit 0; PR URL `https://github.com/HKLHaoBin/civilization-theatre/pull/16`, state `OPEN`, base `main` / `47b8ee987a2fc788ab244c877631e4e718e9869c`, head `issue/i2` / `6901d32f8b89ddb75c7574ddc8bece6eaf1320f0`.
- This receipt-only follow-up records the verified source delivery. Its final receipt commit and exact remote head are read back separately before writing `.worker-stage-i2-fix-r10.json`.
- Review remains `not-started`; no self-review, independent review, approval, merge, CI, release, device, browser, live provider, or model acceptance was performed or claimed.
