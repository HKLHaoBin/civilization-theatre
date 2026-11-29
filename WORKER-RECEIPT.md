Issue #6 crisis response, death, and succession — contributor implementation receipt

Stage
- Relay stage: i6-implementation-r1-20261129
- Child session: local-0278a60252740fb2047dbebaa31101a9c1697bbc30eb2ea4b0a584317ba5649f
- Worktree: D:/Dev/src/civilization-theatre-workers/i6
- Branch: issue/i6
- Base/head at entry: d61844164ea34eb42dc5b99c7cb72ef1d97c6b3a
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

Exact validation commands and exits
- python3 -m unittest app.tests.test_crisis -q — exit 0; 6 tests passed.
- python3 -m py_compile app/crisis.py app/scenario.py app/world.py app/adjudication.py app/actors.py app/coordinator_scheduler.py app/tests/test_crisis.py — exit 0.
- python3 -m compileall -q app — exit 0.
- ruff check app/crisis.py app/tests/test_crisis.py — exit 0.
- python3 -m json.tool app/data/scenarios/crisis-v1-iron-4.json >/dev/null && python3 -m json.tool app/data/scenarios/crisis-v1-iron-5.json >/dev/null && python3 -m json.tool app/data/scenarios/crisis-v1-iron-6.json >/dev/null — exit 0.
- Python scenario validation command for all three crisis packs — exit 0; outputs: crisis-v1-iron-4.json 15127 bytes / 4 countries / 3 stimuli; crisis-v1-iron-5.json 18577 bytes / 5 countries / 4 stimuli; crisis-v1-iron-6.json 22013 bytes / 6 countries / 5 stimuli.
- Persistent initialize/reopen smoke for crisis-v1-iron-4 — first attempt exit 1 with transient EXECUTION_STORAGE_BUSY; retry exit 0; reopened public episode crisis-v1-iron-4 with 3 messages.
- git diff --check — exit 0.

Existing-suite results and blockers
- python3 -m unittest app.tests.test_scenario app.tests.test_world — exit 1. The checkout lacks app/evidence/p011-prepared-scenarios/iron-4.json, iron-5.json, and iron-6.json plus other baseline evidence; world initialization also reports the pre-existing scenario/geography source-digest mismatch. No crisis test failure was inferred from this run.
- python3 -m unittest app.tests.test_lifecycle_product1087 -q — exit 1 under the configured Python 3.14.9 because the suite's Python-version-sensitive AST marker expects an older ast.dump shape (`keywords=[]`). The available Python 3.10.6 interpreter cannot import the current tree because coordinator startup fails at the pre-existing `SQLITE_BUSY` consumer-capture key. Full P09 product coverage is therefore unverified locally.
- ruff check app/crisis.py app/scenario.py app/world.py app/adjudication.py app/actors.py app/coordinator_scheduler.py app/tests/test_crisis.py — exit 1 on the pre-existing codebase lint baseline (212 findings, including existing import/order, broad-exception, and dict-constructor findings). Focused new-file lint passes.
- CI, browser, device, VM, live provider, network, paid/model calls, external databases, and release packaging were not run.
- No review, self-review, merge, force-push, or history rewrite was performed.

Assumptions and compatibility boundaries
- Crisis behavior is opt-in only through crisis_episode; scenarios without it retain the existing public state shape and legacy p04/v1 behavior.
- Crisis scenarios require explicit schema 2/3 country definitions plus p04-event-wakeup-v2-lifecycle and p09-lifecycle-v1.
- Existing P09 death, vacancy, succession, CAS, snapshots, event queue, window, actor-private, provider, and native isolation boundaries remain authoritative.
- I4/I5 soft contracts are not treated as world-fact authorities.
- Inheritance carries only durable public artifact references and newly delivered recipient-private copies; no private session, raw command, or secret is copied into public crisis records.
- Existing baseline evidence/hash/toolchain blockers remain open and are not replaced with fabricated success.

Intended files
- app/crisis.py
- app/scenario.py
- app/world.py
- app/actors.py
- app/adjudication.py
- app/coordinator_scheduler.py
- app/data/scenarios/crisis-v1-iron-4.json
- app/data/scenarios/crisis-v1-iron-5.json
- app/data/scenarios/crisis-v1-iron-6.json
- app/tests/test_crisis.py
- WORKER-RECEIPT.md

Not staged by design
- WORKER-PROMPT-R1.md
- WORKER-STAGE-i6-r1.log
- Any cache, scratch, credential, environment, database, or build output.

External delivery
- Initial implementation commit: 71e50516b3febdf858220a479ed16b8c12ee21c9.
- Initial push of issue/i6 was verified at remote head 71e50516b3febdf858220a479ed16b8c12ee21c9.
- GitHub assigned the created pull request #15: https://github.com/HKLHaoBin/civilization-theatre/pull/15.
- The requested PR #16 did not exist when queried; GitHub assigned the next available PR number #15. No unrelated PR #16 was fabricated.
- Final receipt metadata is updated only after the follow-up receipt commit is pushed and its remote head is read back.
- Completion relay JSON is written only after verified delivery; no fabricated receipt values are used.
