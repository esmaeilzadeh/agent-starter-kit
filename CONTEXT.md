# AI Engineering Starter Band

Portable repository protocol for delegating engineering labor to AI agents while keeping human ownership of intent, policy, and acceptance. Cursor is the first-class runtime binding; the protocol stays copyable into ordinary software repos.

## Language

**Starter Band**:
The portable repository protocol (agent instructions, policies, templates, scripts, modular docs/specs) that a developer copies into a software repo. It is not a multi-agent runtime product. The entire band package lives under the branded root `_band/` (including band scripts, band tests, and band-author docs). Root adapter is `ask` + `AGENTS.md` + `.cursor/`. `ask` is the Agent Starter Band dispatcher — the only root command; it is not a generic `scripts/` folder.
_Avoid_: agent platform, orchestration framework, agent OS, generic `engineering/` as the band root

**Guide**:
The conceptual documentation of Division of Engineering Labor and engineering-system ownership. Shipped as multiple modular files under `_band/guide/`, not one monolith and not under a consumer’s generic `docs/`.
_Avoid_: article (when referring to the shipped docs set), single guide file, root `docs/guide` as the shipped location

**Build Spec**:
The implementation contract for the Starter Band. Shipped as multiple modular files under `_band/spec/` that stay name-stable with the Guide.
_Avoid_: single spec file, implementation plan (that is a workstream Plan artifact), root `docs/spec` as the shipped location

**Engineering Agent**:
One of the numbered labor roles in the band: `00 Explore` (evidence gathering) and `01 Grill` … `10 Accept` (Engineering Pipeline). Names `01`–`10` stay stable with the Guide; Explore is prefixed as `00` rather than renumbering the pipeline.
_Avoid_: bot, assistant (when referring to a band role), subagent (unless meaning a Cursor runtime mechanism)

**Explore Phase**:
The band stage for investigating knowledge gaps about the existing system, technologies, external constraints, and prior solutions. It gathers evidence through inspection, documentation, reproduction, and experiments. Feature exploration hands evidence and remaining human decisions to Grill; standalone investigation ends with its requested report.
_Avoid_: stuffing R&D into Implement, treating chat exploration as canonical state

**Explore Map**:
The durable Explore artifact at `work/<work-id>/explore-map.md`, **only when 00 ran**. Canonical for consumers; may point at an optional tracker map. Must contain a non-empty `Handoff to Intent` before `01 Grill`. A real skip of 00 leaves no map.
_Avoid_: chat as the map, tracker-only Explore without the workstream file

**Grill**:
The stage that clarifies or challenges goals, assumptions, and tradeoffs through questions. Missing facts call for Explore; unresolved preferences call for human decisions. A request may need either stage or both.
_Avoid_: treating every unclear goal as a research gap, treating research findings as product approval

**Structural refactoring**:
Improving code structure while preserving accepted behavior. This is the Refactor step in Red → Green → Refactor. Stage `08 Refactor` covers review-finding resolution, which may instead require defect repair or Spec Change.
_Avoid_: calling a behavior correction structural refactoring

**Grilling Expansion**:
Before a grilling round is eligible for resolution (“all ok” / accept recommendations), each open question must have been expanded enough that alternatives, tradeoffs, and failure modes are visible—not only a one-line A/B/C. If the human asks to expand, or the stakes are high, the agent re-issues the frontier with tables/scenarios before accepting a decision. This applies to band `01 Grill` (and Explore grilling tickets), not only meta wayfinding.
_Avoid_: resolving on bare letter choices with no shared understanding of what A/B/C imply

**Engineering Pipeline**:
The default feature path: Grill → Spec → Spec Challenge → Plan → Implement → Review → Resolve findings (08 Refactor) → Verify → Accept, with Spec Change as interrupt and Explore when facts are missing. Investigation, review, and behavior-preserving maintenance use their scoped routes without inventing a feature.
_Avoid_: calling the whole band “just 01–10” once Explore is in scope

**Workstream**:
An isolated unit of delegated work identified by a `work-id`, with its own branch, `work/<work-id>/` record, and specification links where applicable. Standalone maintenance keeps a bounded scope record without inventing feature artifacts.
_Avoid_: ticket (unless meaning tracker issue), chat thread, session

**Intent Artifact**:
Clarified human What/Why for a Workstream (`work/<work-id>/intent.md`), not a raw request dump.
_Avoid_: prompt, user story (unless the project already uses that term for something else)

**Specification**:
The explicit engineering contract for a Workstream, with a lifecycle status (`PROPOSED` … `CURRENT`). Lived under `specs/`.
_Avoid_: plan, acceptance criteria alone (those are parts of it)

**Revision assessment**:
A reviewed evaluation of the transition between two exact item revisions and
their relevant dependencies in a specified project context.
_Avoid_: approval of a replacement alone, blanket permission for consumers

**Retention assessment**:
A reviewed determination that a named consumer remains eligible with its existing
dependency pin in a specified project context, with every relevant input resolved.
_Avoid_: automatic rebinding, blanket evidence reuse

**Cursor Binding**:
How the Starter Band is expressed inside Cursor. Includes root `ask`, short `AGENTS.md`, pointing bootstrap rules, mandatory `.cursor/hooks` wrapping band scripts, prepared Community Skills, and **generated** `.cursor/` projections of stage contracts via `./band sync` — so Cursor can honor stages without hand-maintained subagent SoT. Stage/binding SoT is `.agents/band/`; `_band/` remains the dispatcher/scripts/docs package. Anything Cursor must honor also exists under `.cursor/`.
_Avoid_: Cursor plugin (unless we later decide that is the distribution form), protocol-only “hope the model opens the file”, hand-maintained eleven Cursor agents as source of truth

**Bindings**:
`.agents/band/bindings/` — portable stage roles and Review pools (`models.defaults.yaml`) plus per-runtime slug tables (`runtimes/cursor.yaml`, `claude.yaml`, `codex.yaml`). `_band/bindings/` are pointers. `./band sync` writes `.cursor/agents`, `.claude/agents`, `.codex/agents`, and `.opencode/agents`. No vendor slug is canonical across runtimes.
_Avoid_: one global default model id; slugs in stage contracts; a new `.agent/` root next to `.agents/skills/`

**Skill Manifest**:
`_band/skills/manifest.yaml` — pinned, reviewable references to external engineering methods. Entries name source (community/main skill repo or package), revision, and role. The consuming repo does not copy skill bodies in by default.
_Avoid_: latest, vendored skill tree, implicit skill pack

**Community Skill**:
A reusable engineering method published in a shared skill repository (npm-like: versioned, referenced, updatable), not authored per product repo. Discovery starts at the open directory [skills.sh](https://www.skills.sh/); install/prepare is done by agent-executable instruction (e.g. skills CLI), not by hand-copying skill bodies into the band.
_Avoid_: copied skill, inlined prompt pack, latest from main, band-vendored skill tree

**Skill Preparation**:
The agent-driven (or script-driven) act of installing Community Skills declared in the Skill Manifest into the runtime’s skill locations, at the pinned revision, so labor can proceed. The Starter Band must instruct how to prepare; it must not require humans to manually vendor skill files.
_Avoid_: “just clone skills into the repo”, silent unpinned install

**Band Protocol File**:
Portable band-owned instruction or policy that defines this Starter Band’s workflow (e.g. `.agents/band/stages/01-grill.md`, policies, templates). Distinct from a Community Skill: the band ships these; skills are dependencies. `_band/agents/*.md` are pointers to those stages.
_Avoid_: calling protocol files “skills” when they are band contracts

**Machine-first document**:
A Markdown file an agent executes or treats as a contract (`specs/`, `_band/spec/`, `.agents/band/`, policies, templates, `AGENTS.md`, `CONTEXT.md`, `work/` artifacts, ADRs, and the default for any `.md` outside the human-facing set). Written with `writing-for-agents`. Does not go through `humanizer`.
_Avoid_: running humanizer on a spec or stage contract

**Human-facing document**:
Root `README.md`, `_band/guide/`, and `_band/docs/demo/` only. Written with `humanizer`.
_Avoid_: treating all `.md` as human-facing

**Band-owned path**:
Files the Starter Band may refresh on upgrade (`.agents/band/`, templates, guide/spec modules, stock scripts, root `ask`, generated `.cursor` projections). Consumers should not edit these if they want clean upgrades.
_Avoid_: editing stock `.agents/band/stages/` in place for local policy

**Consumer-owned path**:
Files upgrade must not overwrite by default: skill manifest, policies (or local policy tree), AGENTS local sections, `.cursor/rules/local/`, `.agents/band.local/`, `_band/agents/*.local.md` (legacy overlay), and optional `_band/bindings/models.yaml`.
_Avoid_: “customize by forking the whole tree”

**Workflow guidance**:
Every session starts on-path. Artifacts are required to move forward; “skip” means skip extra approvals (one defaults-OK, then Accept). `/off-path` is **this chat only** — warn once and follow; do not persist. Policy: `_band/policies/workflow.md`.
_Avoid_: locking Implement; a durable off-path git flag; re-asking bless on every stage

**Git-flow**:
`develop` is the integration branch. `./band start-work` creates `agent/<work-id>` from `develop` or fails closed. Protected `main` is releasable (human merge, tag, push). Policy: `_band/policies/git-flow.md`. Optional in-workstream task branches: `_band/policies/worktree.md`.
_Avoid_: branching workstreams from `main`/`master`; agent merge/tag/push of `main`

**Band upgrade**:
Deliberate bump to a band version/tag via `./band upgrade --version <tag>`, refreshing band-owned paths only, then prepare + sync. Distinct from Community Skill pin bumps in the manifest.
_Avoid_: blind pull of band `main`, `skills update` as band upgrade
