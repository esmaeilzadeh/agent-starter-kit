# Phases, Acceptance, and Mapping

# 35. What not to build in v1

Do not build:

```text
custom multi-agent runtime
full agent transcript database
universal formal verification system
autonomous production deployment platform
automatic rewriting of accepted specs
complex centralized state database replacing Git
```

The starter band is:

```text
repository protocol
+
agent instruction files
+
small deterministic scripts
+
artifacts/templates
+
policy files
```

---

# 36. Implementation phases

## Phase 1 — Repository protocol

Build:

```text
layout
AGENTS.md
templates (including explore-map)
policies
agent instruction files (00 Explore + 01–10)
spec lifecycle conventions
skills manifest + prepare-skills instruction/script
```

## Phase 2 — Safety and traceability

Build:

```text
clean-tree check
start-work
workstream check
verification script
result recording
Skill Preparation wired for Cursor (skills CLI / documented commands)
```

## Phase 3 — Workflow quality

Build:

```text
structured review findings
spec-change workflow
escalation markers
failure-convergence detection
risk classification
```

## Phase 4 — Optional integrations

Only after the repository protocol works reliably:

```text
CI integration
richer skill-update tooling beyond prepare-skills
experiment store
additional runtime adapters beyond Cursor-first
richer dashboards
```

**v1 destination for this band effort:** Phases **1–2** including Explore protocol (not Phase 3 completeness).

---

# 37. Acceptance criteria for the starter band itself

The band is complete when a developer can copy it into an ordinary software repository and:

1. Use **Explore (`00`)** for knowledge gaps and **Grill (`01`)** for unresolved goals or tradeoffs, preparing pinned Community Skills by instruction. Complete standalone research, review, and behavior-preserving maintenance through their scoped routes without inventing feature behavior.
2. Execute a small task through:

```text
Intent
→ Grill
→ Spec
→ Spec Challenge
→ Plan
→ Implement
→ Verify
→ Accept
```

With an active TaskGraph, `Implement` runs Red → Green → Refactor and
independent Review/correction inside each task before integration. `Review` and
`Refactor` remain named specialized roles, but are not added as unconditional
outer phases. See the canonical [`task-loop.md`](../../.agents/band/task-loop.md).

without relying on the previous chat conversation as canonical state.

The resulting repository/process must be able to answer:

```text
Was Explore required? What destination did it hand off?
What were we trying to do?
Why?
Which spec was accepted?
Which policy/skill pins applied?
Which branch did the work use?
Which commit implemented it?
What review findings existed?
What changed after review?
What verification ran?
Which exact commit produced the reported result?
Was human approval required?
Who/what had the authority to accept it?
```

The negative-path test is mandatory:

```text
Start with intentionally dirty working tree
→ ./band start-work
→ must refuse to proceed
```

The spec-change negative path is also mandatory:

```text
Agent attempts to change accepted semantic requirement
→ must not silently modify canonical spec
→ must produce escalation/spec-change artifact
```

---

# 38. Guide ↔ starter-band mapping

The implementation must preserve this mapping:

| Guide concept | Starter-band implementation |
|---|---|
| Explore / wayfinding / R&D on-ramp | `.agents/band/stages/00-explore.md`, `explore-map` template, Explore skills in manifest |
| What / Why | `work/<work-id>/intent.md` |
| Intent Grilling | `.agents/band/stages/01-grill.md` |
| OpenSpec / Specification | `.agents/band/stages/02-spec.md`, `specs/` |
| Specification Challenge | `.agents/band/stages/03-spec-challenge.md` |
| Specification Change | `.agents/band/stages/04-spec-change.md` |
| Planning | `.agents/band/stages/05-plan.md` |
| Delegated implementation | `.agents/band/stages/06-implement.md` |
| Structured review | `.agents/band/stages/07-review.md` |
| Delegated refactor | `.agents/band/stages/08-refactor.md` |
| Verification | `.agents/band/stages/09-verify.md`, `./band verify` |
| Acceptance | `.agents/band/stages/10-accept.md`, `acceptance.md` |
| Guide (modular) | `_band/guide/` |
| Build Spec (modular) | `_band/spec/` |
| Delegation policy | `_band/policies/delegation.md` |
| Risk policy | `_band/policies/risk.md` |
| Verification policy | `_band/policies/verification.md` |
| Skill provenance + preparation | `.agents/band.local/skills/manifest.yaml`, `./band prepare` |
| Humanizer on human-facing docs; writing-for-agents on machine-first files | `.agents/band.local/skills/manifest.yaml` (`humanizer`, `writing-for-agents`), `.cursor/rules/humanizer-docs-specs.mdc`, `.cursor/rules/writing-for-agents-machine-docs.mdc`, ADR 0017 |
| Load-bearing grilling + skill-before-grill | `.agents/band/stages/01-grill.md`, ADR 0016 |
| Human-only tracker/MCP setup | `./band setup`, `.band.env.example` |
| Decision memory | `_band/decisions/` |
| Spec state | `specs/current/`, `specs/proposals/`, status field |
| Worktree / branch / commit discipline | `_band/policies/worktree.md`, `./band check-clean`, `./band start-work` |
| Git-flow | `_band/policies/git-flow.md`, `./band start-work` from `develop` |
| Workflow guidance (not a lock) | `_band/policies/workflow.md`, `./band status` warnings |
| Session-only off-path | `_band/cursor-commands/off-path.md`, `./band sync` |
| Later inbox | `.later/`, `_band/templates/later-work.md` |
| Git hygiene | `./band check-clean`, `./band start-work`, `./band check-workstream`, `./band status` |
| Cursor Binding sync | `./band sync` (reads `.agents/band/`), `.cursor/` |
| Install overlay | `./band install` |
| Result provenance | `./band record-result`, result schema |
| Experiment run provenance | `./band record-run`, `results/<run-id>/` |
| Escalation | policy + workflow gates |
| Acceptance debt | evidence/acceptance state records |
| Engineering-system evolution | review/verification outputs → rule/skill/check improvements |

Do not rename these relationships without also updating the companion guide.

---

# 39. Final implementation principle

The starter band is not intended to prove that AI agents are always reliable.

It is intended to make reliability **observable, bounded, and improvable**.

The core implementation strategy is:

```text
Human intent
→ [Explore for missing facts; Grill for goals and tradeoffs]
→ explicit artifacts
→ bounded agent labor
→ structured handoffs
→ deterministic verification where possible
→ explicit escalation
→ versioned engineering state
→ commit-anchored results
→ human authority where required
```

The band succeeds when a developer can delegate substantial engineering labor without losing the ability to answer:

> **What did we intend, what did the agents do, under which rules, what evidence do we have, and exactly which engineering state produced the result?**
