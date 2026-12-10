# Examples, AGENTS, and Cursor Binding

# 31. Minimal complete example

## 31.1 Missing evidence (Explore)

For a large unclear effort `payments-v2`:

```text
Human
  → knowledge gaps about payment providers and the existing system

00 Explore
  → work/payments-v2/explore-map.md
  → documented research and experiments
  → evidence and remaining human decisions for Grill

01 Grill
  → work/payments-v2/intent.md

… then continue as in 31.2
```

## 31.2 Sufficient evidence (skip Explore)

For `cancel-order`:

```text
Human
  → states What/Why

01 Grill
  → work/cancel-order/intent.md

02 Spec
  → specs/proposals/cancel-order.md

03 Spec Challenge
  → work/cancel-order/spec-challenge.md

Human
  → accepts spec

05 Plan
  → work/cancel-order/plan.md

06 Implement
  → branch agent/cancel-order
  → commit C1

06 Implement task loop
  → Red → Green → Refactor
  → 07 Review → local correction and fresh review
  → integrate task candidate

09 Verify
  → work/cancel-order/verification.json

10 Accept
  → work/cancel-order/acceptance.md

Human approval
  → only where policy requires it
```

If review discovers:

```text
"Current specification is semantically wrong"
```

do not patch the spec silently.

Instead:

```text
04 Spec Change
  → work/cancel-order/spec-change.md
  → decision
  → revised spec
  → affected implementation
  → verification
```

If the problem is not a local semantic fix but the destination itself is wrong, return to `00 Explore`.

---

# 32. Analytics and specification evolution example

Suppose a performance analysis reveals:

```text
Current behavior:
API blocks while payment provider completes.

Analysis:
User only needs immediate acknowledgement.
```

The system should not automatically rewrite the current spec.

Instead:

```text
Analytics result
→ proposed semantic change
→ Spec Change Agent
→ Spec Challenge
→ human decision
→ accepted spec revision
→ implementation
→ verification
```

The experiment result must reference the exact commit it evaluated.

---

# 33. Acceptance example

For a low-risk refactor:

```text
review findings resolved
unit tests pass
type checks pass
integration tests pass
no scope expansion
commit identified
```

Policy may return:

```text
AUTO_ACCEPT_ELIGIBLE
```

For a destructive migration:

```text
verification passes
```

but policy may still require:

```text
HUMAN_APPROVAL_REQUIRED
```

This demonstrates the separation between evidence and authority.

---

# 34. Root `AGENTS.md` contract

The root file should remain short and operational (about ≤30 lines of checklist).

It should instruct every agent that:

```text
This repository uses the AI Engineering Starter Band.

Protocol SoT: `.agents/band/` (stages, bindings, verification). `_band/agents` are pointers.

Classify features, bugs, investigation, review, and maintenance through the workflow policy.
Use 00 Explore for missing facts and 01 Grill for goals, assumptions, or tradeoffs.
Use either or both as needed; standalone research/review ends with its report.
When feature evidence is sufficient, omit Explore and its map; record the skip in intent.
Prepare required pinned Community Skills from .agents/band.local/skills/manifest.yaml.

Before independent Engineering Pipeline work:
- invoke band operations via `./band` (not a generic root scripts/ folder);
- require a clean working tree (`./band check-clean`);
- use a dedicated branch (`./band start-work` from develop; Git-flow);
- identify work-id;
- identify accepted specification;
- read relevant policies;
- prepare pinned skills needed for the role (`./band prepare`);
- before Grill/Explore decision questions: propose extra related skills that would change What/Why, ask before preparing them, pin accepted ones in the repo manifest;
- do not run `./band setup` (human-only; needs a TTY).

During work:
- stay within assigned scope;
- do not silently change What/Why or acceptance criteria;
- follow escalation policy;
- preserve workstream isolation;
- commit meaningful states;
- park mid-work discoveries in `.later/<slug>.md` (not a second live `agent/*`).

Before claiming completion:
- run configured verification (`./band verify`);
- record exact commit SHA (`./band record-result`);
- leave required structured artifacts.
```

Do not copy the entire guide into `AGENTS.md`.

---

# 34a. Thin Cursor Binding

Cursor-only adapter layer. Stage/binding SoT is `.agents/band/`. `_band/` remains the dispatcher/scripts/docs package.

**Must ship so Cursor honors the band:**

```text
ask                                    # Agent Starter Band dispatcher (only root command)
AGENTS.md                              # ≤~30 lines; prepare; Explore name caveat
.cursor/rules/*.mdc                    # bootstrap: point at protocol — do not duplicate policy text
.cursor/hooks.json                     # beforeShellExecution → wrappers
.cursor/hooks/*.sh                     # thin wrappers calling _band/scripts/check-*.sh
.cursor/skills/ or commands/           # generated projections of 00–10 (see ./band sync)
_band/cursor-commands/                  # session-mode sources (e.g. /off-path); sync copies into .cursor/commands/
.agents/skills/                        # prepared Community Skills (gitignore bodies)
```

**`./band sync`** (or prepare step): generates/refreshes Cursor-honored projections under `.cursor/` from `.agents/band/stages/` (skill wrappers and/or slash commands; optional generated agents). `_band/agents/*.md` are pointers. Do not hand-maintain eleven Cursor subagents as a second SoT. Session-mode commands such as `/off-path` are copied from `_band/cursor-commands/` into `.cursor/commands/` (not stage projections).

**Rules:** rules *point*; protocol *owns* text. Logic for Git guardrails lives in `_band/scripts/`; `.cursor/hooks` are mandatory entrypoints. Anything Cursor must honor must exist under `.cursor/` even if a portable source also lives under `_band/` or `.agents/`.

Do not treat protocol files alone as auto-loaded Cursor stages. Defer Cursor Plugins packaging for v1.

---

# 34b. Optional install-into-existing

Provide:

```text
./band install <target-repo>
```

**Primary distribution** remains: clone/copy this template repo.

**Overlay (default) copies:**

```text
_band/     # entire band package (incl. band scripts/tests/docs)
.agents/band/          # stage/binding/verification SoT
.cursor/              # complete Cursor-honored projection
AGENTS.md             # merge/append unless --force
ask                   # Agent Starter Band dispatcher
skills-lock.json      # if present
.band.env.example      # placeholder env; never live tokens
.band/README.md        # tracker.md vs tracker-context.md
```

**Never touches by default:** consumer `docs/`, `scripts/`, `tests/`, application `src/`, unrelated product specs.

**Does not copy** `.agents/skills/` bodies; runs `./band prepare` + `./band sync` after overlay unless `--skip-prepare`.

**Flags:** `--dry-run`, `--force` (overwrite band-owned paths), `--skip-prepare`. Refuse if target is not a git repo. No interactive prompts on the agent path.

---

# 34c. Band upgrade and consumer overrides

Provide:

```text
./band upgrade
```

The band repository **dogfoods** its own `_band/` and Cursor Binding.

**Band-owned** (safe to refresh on upgrade): `.agents/band/`, templates, guide/spec modules, stock scripts, root `ask`, generated `.cursor` projections.

**Consumer-owned** (never clobber by default): `.agents/band.local/skills/manifest.yaml`, policies (or local policy tree), local `AGENTS.md` sections, `.cursor/rules/local/`, `.agents/band.local/`, `_band/agents/*.local.md` (legacy overlay merged at sync time).

Upgrade pulls an **explicit band version/tag** (not blind `main`), refreshes band-owned files, then runs prepare + sync unless `--skip-prepare`. Community Skill updates remain separate deliberate manifest pin bumps.

---
