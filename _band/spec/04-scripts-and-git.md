# Git Guardrails, Scripts, and Workstreams

# 22.9 Root dispatcher (`ask`)

Humans and agents invoke band operations via a single root command named `ask` (Agent Starter Band). Implementation stays under `_band/scripts/` and `_band/skills/prepare-skills.sh`. Do not introduce a generic root `scripts/` for band commands.

Provide:

```text
./band <command> [args]
```

Mapped commands:

```text
./band check-clean              → _band/scripts/check-clean-worktree.sh
./band start-work <work-id>     → _band/scripts/start-work.sh
./band check-workstream <id>    → _band/scripts/check-workstream.sh
./band status [--work-id id] [--json] [--later-only] [--work-only]  → _band/scripts/status.sh
./band verify                   → _band/scripts/verify.sh
./band record-result …          → _band/scripts/record-result.sh
./band record-run …             → _band/scripts/record-run.sh
./band sync                     → _band/scripts/sync-cursor-binding.sh
./band install <repo>           → _band/scripts/install-band.sh
./band upgrade                 → local karband → packaged _band/scripts/upgrade-band.sh
./band prepare                  → _band/skills/prepare-skills.sh
./band setup                    → _band/scripts/setup.sh   # human-only; refuse without a TTY
./band inner-loop …             → _band/scripts/inner_loop/  # validate|status|run|resume|cancel|record-review
```

Unknown command names that match an executable `_band/scripts/<name>.sh` are exec'd. `install-band` / `upgrade-band` copy and refresh root `ask` as band-owned adapter alongside `AGENTS.md` and `.cursor/`.

Future TaskResult v2, coordinator-recorded review, executed candidate checks,
local POSIX state transactions and recovery: `_band/docs/inner-loop-evidence.md`.

## 22.10 Human-only setup (`./band setup`)

Implementation: `_band/scripts/setup.sh`. **Agents must not run it.** Refuse when stdin or stdout is not a TTY (except `--help`). `./band install` stays non-interactive; setup may call install when the human gives another repo path.

Tracker menu: `gitlab` | `github` | `jira` | `none`. `none` skips URL/key; the next action is go back and choose again.

Prefills (all editable): Jira `https://gitlab.com/`. (labeled default, can clear); GitHub `https://jira.partcorp.ir/` or `git remote`; GitLab `https://github.com/`

Binds that tracker’s proper tooling:

- GitLab: official MCP `https://<host>/api/v4/mcp` + browser OAuth. URL only.
- GitHub: official hosted MCP + `GITHUB_TOKEN` via `${env:GITHUB_TOKEN}`.
- Jira: `mcp-atlassian` + `JIRA_URL` / `JIRA_PERSONAL_TOKEN` via env.

Writes gitignored `.band.env` from committed `.band.env.example` (placeholders only). Writes gitignored `.band/tracker-context.md` (current epic/story). Writes `.band/tracker.md` (type + public URL; safe to commit). Merges MCP stubs into `~/.cursor/mcp.json` using `${env:...}` only — never write token values into that file.

Memory menu: `codebase-memory-mcp` (default `${userHome}/.local/bin/codebase-memory-mcp`), skip, or custom command.

# 23. Git guardrails


## 23.0 Worktree, branch, and commit policy

Canonical policy file:

```text
_band/policies/worktree.md
```

Hard rules:

```text
never start labor on an unclean working tree
if dirty: stop and grill the human on uncommitted/untracked paths
do not stash/reset/absorb changes silently
one plan / workstream → one dedicated branch (agent/<work-id>)
that branch is the safety boundary — stepwise commits stay off main/master
commit after each meaningful step on the workstream branch
do not wait for the human to ask before committing (band overrides “only commit when asked”)
do not run multiple related branches in parallel when they modify shared files
optional in-workstream task worktrees: one writer; fast-forward only
```

`./band check-clean` is the deterministic gate (`check-clean-worktree.sh`); agent grilling is required whenever it fails.

## 23.0a Git-flow

Canonical policy:

```text
_band/policies/git-flow.md
```

```text
develop is the integration branch
./band start-work creates agent/<work-id> from develop or fails closed
protected main is releasable — human merge, tag, push
optional agent/<work-id>/task/<id> — runner; fast-forward only onto coordinator
later cards: commit .later/<slug>.md on develop and link a tracker issue
```

## 23.1 `./band check-clean` (`check-clean-worktree.sh`)

Behavior:

```text
exit 0 → working tree clean
exit non-zero → working tree dirty
```

It must not stash, reset, or absorb user changes.

## 23.2 `./band start-work <work-id>` (`start-work.sh`)

Behavior:

```text
1. require clean working tree
2. verify Git repository
3. require a local develop branch (fail closed if missing)
4. create or switch to dedicated work branch from develop
5. create work/<work-id>/ artifacts
6. print current HEAD SHA
7. print active branch
```

Default branch convention:

```text
agent/<work-id>
```

The script must refuse to silently proceed when unrelated local changes exist.

## 23.3 `./band check-workstream` (`check-workstream.sh`)

Before delegated work, verify:

```text
branch is dedicated to current work-id
working tree is clean or changes are explicitly attributable to current work
accepted spec exists
plan exists
```

Exit non-zero means the **default path is incomplete**, not that labor is forbidden (`_band/policies/workflow.md`). On-path: prepare the missing artifact. Dirty tree remains a hard safety failure (via `check-clean`).

This can be called by agent instructions before implementation/review/refactor.

## 23.4 `./band status` (`status.sh`)

Board of band workstreams **without checking out** other branches:

```text
live = local refs/heads/agent/<work-id> that are not fully merged into the default branch
archive = work/<work-id>/ on the default branch with no unmerged agent/<work-id>
(keeping a leftover agent/* after merge does not keep the workstream “live”)
```

`work/` is branch-local; do not treat the current checkout as the global inventory. Do not write a committed `work/INDEX.md`.

It infers a furthest stage from filled artifacts on that ref (`seeded` … `explored` … `intent` … `planned` … `reviewed` … `recorded` … `accepted`). Flags: `--work-id`, `--json`, `--later-only`, `--work-only`.

Live rows may include a **warning** `code-without-plan` when the branch changed files outside `work/<id>/` and `specs/` before a plan exists. That is guidance (`_band/policies/workflow.md`), not a failure.

After Accept, merge the workstream branch so `main`/`master` becomes the archive.

`.later/` cards are not live. Default `./band status` prints them as a second block from the current checkout (skip `README.md`). `--later-only` / `--work-only` print one inventory. `--work-id` filters workstreams and omits later. No later-inbox subcommand and no issue-tracker sync.

## 23.5 Session-only `/off-path`

Every new Cursor session starts **on-path**. `/off-path` switches **this chat only**. Warn once, then follow.

Do not write `work/*/band-path`, flip intent, or add a repo flag. There is no `/on-path` command and no durable off-path flag.

Source: `_band/cursor-commands/off-path.md`. `./band sync` copies it to `.cursor/commands/off-path.md`. Install/upgrade treat `_band/cursor-commands/` as band-owned.

On-path, artifacts stay required on `01`–`10`. Skip means skip extra *approvals* (one defaults-OK, then Accept). Missing artifacts while still on-path: prepare from defaults, confirm once, continue. Policy: `_band/policies/workflow.md`.

---

# 24. Verification script

Provide:

```text
./band verify
```

Implementation: `_band/scripts/verify.sh` (thin). CheckPlan lives in `.agents/band/verification/`.

It should:

```text
detect project/package manager where possible
read project-specific configuration
run configured mandatory checks
fail on mandatory failures
print exact commit SHA
emit machine-readable verification output
```

Do not hard-code NestJS, Node, Python, Rust, or any other specific technology into the core.

Provide extension/configuration points for the consuming repository.

---

# 25. Result recording script

Provide:

```text
./band record-result …
```

Implementation: `_band/scripts/record-result.sh`. It accepts a result file or flags (`--work-id`, `--commit-sha`, `--result`).

It should validate or inject:

```text
current commit SHA
work ID
spec reference
verification reference
```

It must refuse to record a result when no exact commit SHA can be obtained.

A result such as:

```text
"new version is faster"
```

is not valid without an identifiable code state.

## 25.1 Experiment run recording (`./band record-run`)

Workstream Accept stays on `record-result`. Experiment / eval runs use a separate command:

```text
./band record-run --run-id <id> --commit-sha <sha> --metric <value>
```

Implementation: `_band/scripts/record-run.sh`. Optional: `--notes`, `--out` (default `results/<run-id>`).

Refuses: missing SHA; dirty tree; SHA ≠ `HEAD`; missing `config.yaml` in the run dir.

Writes: `run_manifest.json` (`eval-run-meta/v1`), `summary.json` (metric + `run_meta`), and a row in `results/RUN_REGISTRY.md` citing path + SHA + metric.

Product trainers or viewers (for example a demo MLP) are not band protocol. They may call `record-run`; they do not replace it.

---

# 26. Failure convergence

The starter band must protect against non-converging autonomous loops.

Example:

```text
Review A
→ Refactor
→ Review A
→ Refactor
→ Review A
```

After a configurable number of unsuccessful repair cycles, stop and escalate.

A conservative default is:

```text
2–3 unsuccessful repair cycles
```

Do not treat unlimited retry as free labor.

Retries consume:

```text
compute
latency
human attention
risk budget
```

---

# 27. Conflict resolution

The policy should define precedence among competing constraints.

Suggested starting point:

```text
explicit human requirement
    > domain invariant
    > security/safety constraint
    > accepted specification
    > correctness
    > reliability
    > performance
    > maintainability/style
```

This is a template, not a universal law.

The project must customize it.

Model majority must not be the default authority.

---

# 28. Acceptance debt visibility

The starter band should be able to expose at least a lightweight signal when work has accumulated without sufficient evidence.

A simple implementation may track:

```text
work items completed
verification records present
acceptance decisions present
unresolved high-risk findings
```

The band does not need a complex dashboard in v1.

It must at least make it possible to identify:

```text
engineering output without corresponding evidence
```

---

# 29. Provenance and state storage boundaries

The starter band must distinguish three classes of data.

## 29.1 Durable engineering state

Keep in repository/version control when appropriate:

```text
code
specs
project-specific rules
policies
decisions
skill manifest
acceptance artifacts
verification references
```

## 29.2 Compact execution/provenance records

Keep as repository artifacts or external result records:

```text
run ID
commit SHA
spec reference
policy/skill references
verification ID
result ID
```

## 29.3 Raw execution telemetry

Do not store by default:

```text
full prompts
full context dumps
all tokens
every tool call
all retry transcripts
```

Store those separately only when an explicit audit/security/debugging requirement exists.

---

# 30. Workstream directory convention

For a task `cancel-order`:

```text
work/cancel-order/
├── explore-map.md       # only when Explore ran
├── intent.md
├── spec-challenge.md
├── spec-change.md      # only when needed
├── plan.md
├── review.md
├── verification.json
└── acceptance.md
```

Canonical spec proposal:

```text
specs/proposals/cancel-order.md
```

Canonical current spec after the required lifecycle:

```text
specs/current/cancel-order.md
```

Branch:

```text
agent/cancel-order
```

## 30.1 Mid-work later inbox

When a new job appears during a running workstream, park it — do not start a second live `agent/*` in the same session unless the human explicitly sequences another job.

```text
.later/<slug>.md          # parked card; commit on develop + tracker issue
.later/README.md          # committed; explains the inbox
_band/templates/later-work.md
```

Cards are not live workstreams. Do not commit them on the active `agent/<work-id>` branch; commit on `develop` and link a tracker issue (`_band/policies/git-flow.md`). Start later in a new session with `./band start-work <new-work-id>`. `./band status` lists parked cards as a later block from the checkout (`--later-only` / `--work-only`; `--work-id` omits later). No later-inbox subcommand.

`AGENTS.md` and `work/README.md` tell agents to park here.

---
