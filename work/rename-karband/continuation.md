# Durable continuation — INCOMPLETE WIP, NOT A RELEASE

Last checkpoint date: 2026-12-10. This record was requested explicitly by the human: “store the process state in a reliable way that you can continue it later.” The overall rename remains authorized; this checkpoint is not a request to stop and is not completion or acceptance.

## Request and authority

Rename AskIt/askit to Karband/karband and product ask/kit naming to band throughout commands, paths, skills, configs, environment variables, schemas, docs, comments, tests, packaging and adapters. Preserve ordinary English ask, unrelated substrings such as task/TASK/masking/toolkit, and valid external identities/URLs. This is behavior-preserving maintenance, not a feature. Preserve existing behavior, checks, validation, error handling, file modes and symlinks. No merge, release, publish or installed runtime migration is authorized.

User model assignments: all production coding uses gpt-6-luna with high effort; coordination and independent review use gpt-6.1-sol with medium effort; any spec challenge uses gpt-6.1-sol high. Ponytail full is active. User explicitly authorized trust for the checkout/current work. Installed askit remains separate workflow tooling; candidate source is tested via ./band after rename.

## Locations and revisions

Original checkout: /home/mohamad/Projects/UNI/ai-agent-start-kit, branch agent/remove-checkout-trust at 6e5a42d3 when recovery began. It had a clean tracked tree but ignored unretained runtime under work/remove-checkout-trust/traceability/model-state, making installed check-clean fail. Preserve all those original files; never silently stash/delete them.

Maintenance branch: maintenance/rename-karband, based on develop 6f0aef5e (Pin README installer to v2.2.2). This intentionally does not merge unrelated trust-removal feature work. Initial isolated worktree /tmp/karband-rename is being moved after this checkpoint to /home/mohamad/Projects/UNI/karband-rename with git worktree move. Use git worktree list to locate it; all committed objects/branch remain in the original repository regardless of /tmp lifetime. Scope commits: 43cd58b5 and e813ac7c. The WIP commit containing this record is discoverable via git log maintenance/rename-karband.

## Current implementation state — UNUSABLE / UNVERIFIED

A mechanical rename pass attempted 460 active tracked path changes, with zero target collisions in its initial mapping. band and karband entrypoints exist. A missing-directory-component defect was then corrected by moving .ask→.band, _ask→_band, .agents/ask→.agents/band, and .agents/ask.local→.agents/band.local.

DO NOT release or assume this candidate works. The first content transformer has an off-by-one URL placeholder restoration bug and a broad uppercase substitution bug. Active files contain permuted URLs and TASK→TBAND corruption. ./karband --help fails syntax near fi at line 215. Example initializer was originally `${KIT_SOURCE_REPO:-https://github.com/esmaeilzadeh/agent-starter-kit.git}`; broken output substitutes an unrelated #install-askit URL and drops the closing brace. Many URL examples are affected, not only this initializer.

Known preliminary review findings:

- URL permutation/syntax defects in _band/scripts/distribution.py (around 101/183), karband, setup.sh tracker prefills, .github/scripts/build-deb.sh interpreter URL/Homepage, copyright and README. Restore each original URL exactly from immutable baseline, not a guessed equivalent.
- TASK corruption includes EM015_TBAND_ID, BAND_TRACEABILITY_TBAND_ID, _RUNTIME_TBAND_STATUSES, PLAN_TBAND_DISCOVERY_VERSION. Preserve TASK/task words and identifiers while replacing distinct ASK/ASKIT/KIT product segments.
- Unmapped filenames include _band/tests/test-ask*.sh, test-askit*.sh, test-sync-canonical-ask.sh, and .agents/band/verification/presets/ask-kit.yaml although scaffold chooses band.
- Bare command `ask` remains in client-runtime-paths.txt and Python literals such as .github/scripts/test-deb-client.py around69; KIT_SOURCE_REPO/KIT_REF/KIT_COMMIT, kit_root, standalone help banner, ./ask comments/UI/setup/shared-binding strings remained in observed partial pass.

Transient helpers /tmp/karband-rename.py and /tmp/karband-path-audit.py are NOT required to resume and MUST NOT be reused as authoritative transformation. The first is known broken (URL token/restoration index off by one). All original tracked content is recoverable from git show 6f0aef5e:<original-path>. Reconstruct active files from that immutable source using one deterministic, checked mapping rather than layering repairs over ambiguous corruption. Keep this WIP commit for audit; avoid reset/discard of any new human edits.

## Preservation boundary and audit requirement

All pre-existing work/** bytes and paths remain historical records, including interconnected approvals/digests/model state/execution evidence. Preserve them exactly; the new work/rename-karband record is the exception owned by coordination. Current specs/current and product documentation are in rename scope. results/ contains only README.md and RUN_REGISTRY.md, so those docs are in scope. Existing PDF/PPTX binary internals cannot be plain-text rewritten; paths may be renamed and content limitations must be recorded. External upstream repository URLs remain exact even though they contain old names.

Before completion, audit residual active old names and record an explicit allowlist (ordinary language, external identities/URLs, any justified migration fixtures). No stale active command/path/skill/env product names may be silently retained. Check target-map collisions for every path component and basename; ask/kit both become band and ask-kit preset needs one coherent name.

## Executed workflow/checks and evidence limits

Installed askit session and access-check passed in original checkout. Isolated worktree also passed installed askit session, access-check, trust (explicit existing authorization) and check-clean before production edits. Scope commits recorded route and historical boundary. No setup was run.

After directory correction, ./band access-check passed and ./band --help printed correct new usage but stale old banner. A combined shell probe ran bash -n band karband and other commands; its final zero status did NOT establish karband syntax success. Independent ./karband --help then failed with syntax error. There is NO successful renamed full verification, sync, Python discovery, independent final review or completion evidence yet. No usable candidate commit exists before this WIP checkpoint.

Independent Sol medium reviewer read baseline trust/private release records, sparse package manifest, ownership/checksum-safe bindings/wrappers, install/upgrade and generated stage pointers, then performed only preliminary unfinished-diff audit. Reviewer made no edits. It is paused for worktree relocation. Luna high coder is also paused, and must be resumed explicitly at durable path.

## Next actions (continue authorized rename)

1. Locate maintenance worktree with git worktree list; inspect branch, git status, this record and recent commits. Run installed askit session and access-check. Reuse existing trust authorization only within recorded scope; installed checkout trust may change after edits. Preserve original checkout runtime records.
2. Resume production coder as gpt-6-luna high at durable worktree path. Reconstruct active sources from immutable develop base 6f0aef5e; preserve existing work/** and coordinator records. Implement deterministic token/context mapping, preserving URLs exactly per file. Use a single combined substitution or robust per-file protected spans. Add a small assert self-check for mapping: TASK/task/masking unchanged; ask/askit/ASK/ASKIT/KIT product segments changed; URLs exactly unchanged; .ask/_ask/exact ask dirs and hyphen basenames mapped; no target collisions. Avoid reusing corrupted WIP text as source.
3. Immediately run bash -n band and bash -n karband independently, compile affected Python, ./band --help, ./karband --help and affected launcher/install checks. Repair observed rename-caused failures without weakening checks.
4. Run candidate ./band sync after stage/binding changes. Stage/commit meaningful corrected production checkpoint. Independent Sol medium reviewer must review committed candidate and connected paths; fix actionable findings and re-review changed portions.
5. Run repository-level ./band verify with neither ASK_WORK_ID nor BAND_WORK_ID override; default CheckPlan has 38 shell checks plus traceability discovery and covers only some other Python suites. Also run python3 -m unittest discover -s _band/tests -p 'test_*.py' (or explicitly justified complete affected families) for this broad rename. Record actual results/failures and candidate SHA; diagnose baseline vs rename failures using policy.
6. Run residual product-name/path/env/skill scan with documented allowlist, confirm historical work tree untouched versus 6f0aef5e, modes intact, no lost files/collisions, coherent package manifests/install/completions. Record verification and limitations, commit complete result. No merge/publish without authorization.

Relocation completed: WIP snapshot dedb5d94268f8060111a89d801f7c5948f205ff8 is committed on maintenance/rename-karband and the worktree is now /home/mohamad/Projects/UNI/karband-rename. git worktree move could not cross filesystem devices; preserving filesystem mv followed by git worktree repair repaired this worktree registration. Repair also reported an unrelated pre-existing demo worktree whose .git is not a file; it was left untouched. New worktree root, HEAD, clean status and worktree list were verified. Do not rely on the removed /tmp/karband-rename path.

## Restart implementation checkpoint — 2026-12-18

A fresh candidate was reconstructed from committed baseline b9f8a685 in `/tmp/karband-restart.zI3ebGhF/candidate`; production checkpoint commits are 12dd0a8c, 60726816, and 173f0eda. The first pass is followed by review fixes; do not treat it as accepted or verified. Path mapping had 0 collisions. Historical work records outside this workstream were left untouched.

Current evidence: `./band sync`, shell syntax checks for `band` and `karband`, focused tests for client ignores, agent checkpoints, agent models, verify scaffold, launcher, and engineering-model-required pass. `./band model validate --work-id agent-context-checkpoints` passes. All 7 baseline-valid stored models validate after preserving digest-bound current spec bytes and applying a capture-only mapping for the one retired `_ask/.../validation.py` reference. `client-workflow-hooks` still has the same test-plan spec digest mismatch observed on baseline. Full candidate `./band verify` is pending coordinator execution; baseline `./ask verify` was 44/47 with only three known inner-loop orchestrator fixture failures.

Remaining: complete residual product-name and URL audit; review the three production commits independently; run candidate repository verification offline with the cached package source; fix only rename-caused failures; preserve the model/schema compatibility boundaries and source URLs. No publish, install, or primary-worktree edits.

## Restart repair checkpoint — 2026-12-18

The primary worktree remains clean at baseline merge b9f8a685; the restarted candidate and repair checkout are separate and pending full verification. Repair commits through 131ced65 are isolated at `/tmp/karband-restart.zI3ebGhF/repair`. Focused test evidence and unresolved items below do not constitute repository-level verification or acceptance.

Rename-caused repairs include the forbidden `BAND_*` verification environment controls, launcher and fresh-install binding paths, real v2.0.1 upgrade compatibility, exact old stock command collision recognition, completion/package cache paths, environment identifiers, and `tkarband`/`tband` corruption fixes. Focused passing commands: client credentials (5), client workflow hooks (7, including actual v2.0.1 install/upgrade), agent checkpoints (7), verification allowlist, confirmation, completion installer, Karband completion, canonical sync, first run, self-install, Codex skill parity, and shared runtime smoke. Full verification on the repair commit remains pending.

Historical/digest-bound names intentionally retained: three current specs with exact baseline bytes (`agent-context-checkpoints`, `client-security-hardening`, `client-workflow-hooks`); the single historical source path `_ask/scripts/engineering_model/validation.py`, handled only in snapshot capture when missing; legacy `.ask` binding and `.ask.env` migration inputs; upstream installer URLs and their upstream `#install-askit` anchors. `client-workflow-hooks` has a test-plan digest mismatch on both baseline and candidate. Seven of eight stored Engineering Models validate on the candidate; the eighth now validates through the scoped source-path lookup.

Wire identities are not renamed in this behavior-preserving pass: 63 persisted `ask-*/vN` schema identifiers (including test plans, Engineering Models, TaskGraph/result/evidence and workflow-reference records) are read/write compatibility contracts embedded in current and historical artifacts; changing them requires a versioned dual-reader migration. Git authority namespaces `refs/ask/{accepted-tests,accepted-tests-history,inner-loop,quarantine,references}` and the `ask-locks` common-directory lock remain as durable external state; moving them would require an explicit ref migration and compatibility plan. These are open naming migrations, not claimed complete. Legacy user environment inputs `ASK_TRACKER*`, `ASK_EPIC`, `ASK_STORY`, `ASK_PYTHON`, and `ASK_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS` remain read-compatible; new producers use `BAND_*`.

Next: coordinator pins and runs full CheckPlan plus package and traceability checks on the latest repair commit; compare every failure against baseline, review remaining schema/ref migration decision, complete residual-name/URL audit, and update this record with actual commit SHA and execution evidence. No publication or installed runtime migration.

## User-requested stop — 2026-12-18

The user chose option 2, then asked to store all state and stop because the session budget was down to 5%. The primary checkout is clean on `maintenance/rename-karband` at `b9f8a685` (parents `3a1404d0` and `246eea3e`). Its tree matches `develop` at `246eea3e` except for the two original `work/rename-karband/` records, which match `3a1404d0` exactly. The restarted implementation is pinned locally on `maintenance/rename-karband-restart`, with candidate source `585349b4` and this work-record checkpoint on top. The repair worktree is `/tmp/karband-restart.zI3ebGhF/repair`; resume from the Git branch if that temporary path disappears. The old WIP is recoverable through the first parent of the baseline merge. No push or installed-runtime migration was performed.

Verification recorded by exact source revision:

- `b9f8a685` baseline CheckPlan: 44/47 passed, including 154 offline packaged command assertions. Its three failed inner-loop suites encountered a model-handoff fixture under CheckPlan. A representative reliability case passed when run without inherited `ASK_ROOT` and `ASK_RUNTIME`. Additional Python discovery outside CheckPlan ran 266 tests with 9 failures and 3 errors. The `client-workflow-hooks` Engineering Model already had its spec digest mismatch on this baseline.
- `ba673fb0` initial candidate CheckPlan: 30/47 passed. Additional Python discovery ran 267 tests with 46 failures and 19 errors; these are from before the repair commits. Independent reviews found missing manifest, launcher and preset paths, then the environment allowlist regression. Those issues are addressed by the repair commits and await review at the latest source revision.
- `6ea6d5f0` targeted rechecks: client hooks (7), credentials (5), checkpoints (7), env protection, inner-loop smoke, and workflow references (5) passed. Traceability ran 37 tests with one failure and three skips. The remaining failure was `test_I09_runtime_agent_sync_preserves_candidate_tree`, where consumer sync exited 1 with no output. Shared/package checks ran 14 tests with two failures. The package launcher could not find its bundled Python, addressed in `131ced65` and unverified in the package. `test_two_clients_keep_independent_flows_skills_and_model_mappings` expected the shared-stage pointer and found the client customization pointer instead.
- `131ced65` passed the confirmation, completion installer, launcher completion, canonical sync, first run, self-install, and Codex parity tests. `585349b4` includes those changes and removes the obsolete canonical-sync fixture path. There is no full CheckPlan, packaged E2E, or independent review pass for `585349b4`. Seven of eight stored models passed validation on both baseline and the repaired candidate. The eighth has the same `client-workflow-hooks` digest failure on both.

Next authorized work, only after the user resumes: reproduce the two remaining sync findings on `585349b4`, rerun the packaged and repository CheckPlans, compare additional Python failures against baseline, obtain independent review, and decide the documented persisted schema/ref migrations. No readiness, acceptance, or release is claimed. Scratch logs are in `/tmp/karband-restart.zI3ebGhF/` while that directory exists. No verification process was left running.
