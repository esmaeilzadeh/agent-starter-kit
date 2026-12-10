# Guide ↔ Build Spec mapping

Index from Guide concepts to band implementation paths. Prefer modular files under `_band/`. Humans and agents invoke band operations via `./band` (implementation under `_band/scripts/` and `skills/prepare-skills.sh`).

| Guide concept | Guide module | Band implementation |
| --- | --- | --- |
| Explore / wayfinding / R&D on-ramp | [02-workflow](guide/02-workflow.md) | [`.agents/band/stages/00-explore.md`](../.agents/band/stages/00-explore.md), `explore-map` template, Explore skills in manifest |
| What / Why | [02-workflow](guide/02-workflow.md) | [`work/<work-id>/intent.md`](../work/<work-id>/intent.md) |
| Intent Grilling | [02-workflow](guide/02-workflow.md) | [`.agents/band/stages/01-grill.md`](../.agents/band/stages/01-grill.md), ADR 0016 (load-bearing + band-before-prepare) |
| OpenSpec / Specification | [02-workflow](guide/02-workflow.md) | [`.agents/band/stages/02-spec.md`](../.agents/band/stages/02-spec.md), `specs/` |
| Specification Challenge | [02-workflow](guide/02-workflow.md) | [`.agents/band/stages/03-spec-challenge.md`](../.agents/band/stages/03-spec-challenge.md) |
| Specification Change | [02-workflow](guide/02-workflow.md) | [`.agents/band/stages/04-spec-change.md`](../.agents/band/stages/04-spec-change.md) |
| Planning | [02-workflow](guide/02-workflow.md) | [`.agents/band/stages/05-plan.md`](../.agents/band/stages/05-plan.md) |
| Delegated implementation | [02-workflow](guide/02-workflow.md) | [`.agents/band/stages/06-implement.md`](../.agents/band/stages/06-implement.md) |
| Structured review | [02-workflow](guide/02-workflow.md) | [`.agents/band/stages/07-review.md`](../.agents/band/stages/07-review.md) |
| Delegated refactor | [02-workflow](guide/02-workflow.md) | [`.agents/band/stages/08-refactor.md`](../.agents/band/stages/08-refactor.md) |
| Verification | [02-workflow](guide/02-workflow.md) | [`.agents/band/stages/09-verify.md`](../.agents/band/stages/09-verify.md), `./band verify` |
| Acceptance | [03-methods-governance](guide/03-methods-governance.md) | [`.agents/band/stages/10-accept.md`](../.agents/band/stages/10-accept.md), `acceptance.md` |
| Guide (modular) | [guide/README](guide/README.md) | [`_band/guide/`](guide/) |
| Build Spec (modular) | [spec/README](spec/README.md) | [`_band/spec/`](spec/) |
| Delegation policy | [03-methods-governance](guide/03-methods-governance.md) | [`_band/policies/delegation.md`](policies/delegation.md) |
| Workflow guidance (not a lock) | [02-workflow](guide/02-workflow.md) | [`_band/policies/workflow.md`](policies/workflow.md), `./band status` warnings |
| Session-only off-path | [02-workflow](guide/02-workflow.md) | [`_band/cursor-commands/off-path.md`](cursor-commands/off-path.md), `./band sync` |
| Later inbox | [02-workflow](guide/02-workflow.md) | `.later/`, [`_band/templates/later-work.md`](templates/later-work.md) |
| Risk policy | [03-methods-governance](guide/03-methods-governance.md) | [`_band/policies/risk.md`](policies/risk.md) |
| Verification policy | [03-methods-governance](guide/03-methods-governance.md) | [`_band/policies/verification.md`](policies/verification.md) |
| Skill provenance + preparation | [03-methods-governance](guide/03-methods-governance.md) | [`_band/skills/manifest.yaml`](skills/manifest.yaml), `./band prepare` |
| Humanizer on human-facing docs; writing-for-agents on machine-first files | [03-methods-governance](guide/03-methods-governance.md) | manifest `humanizer` + `writing-for-agents` pins, [`.cursor/rules/humanizer-docs-specs.mdc`](../.cursor/rules/humanizer-docs-specs.mdc), [`.cursor/rules/writing-for-agents-machine-docs.mdc`](../.cursor/rules/writing-for-agents-machine-docs.mdc), ADR 0017 |
| Decision memory | [03-methods-governance](guide/03-methods-governance.md) | [`_band/decisions/`](decisions/) |
| Spec state | [guide/README](guide/README.md) | [`specs/current/`](../specs/current/), [`specs/proposals/`](../specs/proposals/), status field |
| Git hygiene | [guide/README](guide/README.md) | `./band check-clean`, `./band start-work`, `./band check-workstream`, `./band status` |
| Cursor Binding sync | [guide/README](guide/README.md) | `./band sync` (reads `.agents/band/`), `.cursor/` |
| Install overlay | [guide/README](guide/README.md) | `./band install` |
| Human-only tracker/MCP setup | [guide/README](guide/README.md) | `./band setup`, `.band.env.example` |
| Result provenance | [03-methods-governance](guide/03-methods-governance.md) | `./band record-result`, result schema |
| Experiment run provenance | [03-methods-governance](guide/03-methods-governance.md) | `./band record-run`, `results/<run-id>/` |
| Escalation | [guide/README](guide/README.md) | policy + workflow gates |
| Acceptance debt | [03-methods-governance](guide/03-methods-governance.md) | evidence/acceptance state records |
| Engineering-system evolution | [guide/README](guide/README.md) | review/verification outputs → rule/skill/check improvements |
| Worktree / branch / commit discipline | [03-methods-governance](guide/03-methods-governance.md) | [`_band/policies/worktree.md`](policies/worktree.md), `./band check-clean` |
| Git-flow | [03-methods-governance](guide/03-methods-governance.md) | [`_band/policies/git-flow.md`](policies/git-flow.md), `./band start-work` from `develop` |

See also [spec/06-phases-and-acceptance.md](spec/06-phases-and-acceptance.md) §38.
