# Policies, Skills, and Context

# 15. Pre-built agent contracts

Apply `_band/policies/workflow.md#request-route-gate` before stage selection.
Feature contracts below retain their artifacts and authority gates; standalone
investigation/review and behavior-preserving maintenance use their scoped
deliverables from that policy. Canonical executable stage instructions live in
`.agents/band/stages/`; generated client instructions come from those files.

## 15.0 00 Explore Agent

Investigate missing facts about the existing system, relevant technologies,
external constraints, prior solutions, and documentation or web sources. Record
sources, observations, experiments, and remaining gaps separately from decisions.

Follow `.agents/band/stages/00-explore.md` and
`_band/policies/workflow.md#explore-and-grill-entry`. Feature exploration produces
`work/<work-id>/explore-map.md` with a non-empty handoff to Grill; the handoff may
contain unresolved human decisions. Standalone investigation ends with its
requested report. Goals and tradeoffs are clarified through Grill, using either
stage or both as needed.

Prepare pinned Explore Community Skills via Skill Preparation. Before decision
grilling, offer extra skills as selectable choices; prepare only selected skills
and pin them in the repo manifest. Keep investigation within its authorized scope.

---

## 15.1 01 Grill Agent

Purpose:

```text
Turn ambiguous human intent into an explicit Intent Artifact.
```

Must:

```text
before the first numbered question: offer related extra Community Skills that would change What/Why as selectable choices; prepare only selected skills and pin them in the repo manifest
ask only load-bearing questions
expand each numbered question before resolution (alternatives, tradeoffs, failure modes — not bare A/B/C alone)
state a short “I’ll assume…” list; “defaults OK” covers it
do not ask facts already in the repo
distinguish What from Why
identify non-goals
identify unresolved decisions
stop when human judgment is required
never treat “all ok” as valid if a load-bearing question was never expanded
```

Must not:

```text
invent business decisions
jump into implementation prematurely
pretend unresolved ambiguity is resolved
auto-approve recommended answers without explicit human confirmation
resolve on letter choices the human has not had expanded enough to refuse with understanding
```

Output:

```text
work/<work-id>/intent.md
```

### Grilling Expansion

**Skill-before-grill:** Before the first numbered question, search for related Community Skills (skills.sh / find-skills / `.agents/skills`). Propose at most three, and only if a skill would change What/Why. **Ask before preparing any extra skill.** Do not auto-download. For each accepted skill: add/update `.agents/band.local/skills/manifest.yaml` with an explicit `revision` (never `latest`), then `./band prepare`. That pin stays for later work in this repo. Skip the propose step when no extra domain skill would change What/Why. Already-pinned required manifest skills still prepare as today.

**Frontier filter:** Number a question only if it is hard to reverse, is What/Why/non-goal, the recommendation might be wrong, or it blocks other decisions. Do not ask trivia with an obvious repo default. Do not ask facts from files, ADRs, or `CONTEXT.md`. Cap depth at destination, constraints, non-goals.

**Two blocks:** (1) expanded load-bearing questions; (2) short “I’ll assume…”. “Defaults OK” / “all recs” covers the assume-list. Only numbered questions need alternatives/tradeoffs/failure modes. Never auto-approve a real decision. Never treat “all ok” as valid if a **load-bearing** question was never expanded.

ADR 0007 applies to numbered questions only. ADR 0016 records this rule.

---

## 15.2 02 Spec Agent

Purpose:

```text
Turn clarified intent into an explicit engineering specification.
```

Must:

```text
preserve What and Why
make constraints explicit
define observable acceptance criteria
separate requirements from implementation preferences
mark uncertainty explicitly
trace derived requirements to approved intent, assumptions, or accepted contracts
return unresolved product choices to the human before dependent work
```

Output:

```text
specs/proposals/<work-id>.md
```

---

Specification authority is defined in
`_band/policies/workflow.md#intent-approval-and-specification-authority`. Mark a spec
CURRENT only after its behavior choices are supported or resolved by the human;
intent approval does not authorize choosing an unstated cancellation deadline.

## 15.3 03 Spec Challenge Agent

Purpose:

```text
Challenge the specification before implementation.
```

Must:

```text
look for ambiguity
look for conflicting constraints
construct concrete counterexamples
challenge acceptance criteria
look for unsupported assumptions
trace product behavior choices to approved intent, accepted contracts, or human decisions
escalate unsupported choices before dependent planning or implementation
check alignment with Why
```

Output:

```text
work/<work-id>/spec-challenge.md
```

Gate:

```text
PASS → eligible for acceptance
ESCALATE → investigate facts, consult on technical judgment, or seek human preferences/authority under the workflow policy
```

---

## 15.4 04 Spec Change Agent

Purpose:

```text
Turn discovered semantic problems into explicit specification-change proposals.
```

Triggers:

```text
analytics reveals new intended behavior
implementation exposes a requirement conflict
review reveals semantic mismatch
acceptance criteria are discovered to be wrong
```

Must:

```text
preserve the current accepted spec
show why a change is proposed
identify impact
identify alternatives
request the required decision
```

Must not:

```text
rewrite current specs silently
change acceptance criteria merely to make tests pass
change business semantics without the required authority
```

---

## 15.5 05 Plan Agent

Purpose:

```text
Derive the implementation plan from an accepted specification.
```

Must:

```text
reference exactly one accepted spec
identify affected components
identify dependencies
identify verification steps
identify escalation points
identify possible spec-change triggers
```

Must not redefine the requirement.

---

## 15.6 06 Implement Agent

Purpose:

```text
Perform delegated implementation labor.
```

Default preconditions (`./band check-workstream`; guidance, not a lock):

```text
clean working tree
dedicated branch
accepted spec
active plan
no unrelated uncommitted changes
```

For feature work, missing spec/plan means the default path is incomplete: on-path, prepare those artifacts from accepted defaults (`_band/policies/workflow.md`). Clean working tree remains a hard safety gate.

Default branch convention:

```text
agent/<work-id>
```

Must not:

```text
modify unrelated work
rewrite acceptance criteria to make tests pass
bypass policy
perform forbidden high-risk actions
continue through a mandatory escalation gate
```

At meaningful milestones, create commits so that important engineering states are recoverable and attributable. Do not wait until the plan finishes, and do not wait for the human to ask before committing on the dedicated `agent/<work-id>` branch (see worktree policy).

---

## 15.7 07 Review Agent

Purpose:

```text
Independently inspect implementation against the accepted specification and project policy.
```

Must produce structured findings.

It should prefer evidence and concrete locations over generic criticism.

A review agent is not the sole acceptance mechanism.

---

## 15.8 08 Refactor Agent

Purpose:

```text
Resolve actionable review findings without silently changing requirements.
```

Input:

```text
accepted spec
review.md
current code
project rules
```

Stage 08 resolves review findings. Structural refactoring preserves behavior
and uses the TDD Refactor step; existing-contract defects use reproduction and
Red → Green repair; required contract changes use Spec Change. Follow
`.agents/band/task-loop.md` for candidate checks and fresh review.

For each finding outside an active TaskGraph:

```text
FIX
ACCEPT WITH RATIONALE
ESCALATE
```

A finding may not be marked FIXED without the relevant verification being rerun.

If the finding implies a spec change, call the Spec Change workflow.

---

## 15.9 09 Verify Agent

Purpose:

```text
Produce evidence appropriate to the changed system and risk class.
```

At minimum, discover and run the repository's existing checks as applicable:

```text
type checks
lint
unit tests
integration/e2e tests
build
security checks
configured project checks
```

Do not hard-code a universal Node/Nest command set.

The verifier should inspect repository configuration and use project-specific commands.

It must record the exact commit SHA. Diagnose failures using
`_band/policies/verification.md#failure-diagnosis`: distinguish implementation
repair, verification/test-data/environment repair, contract changes, and blockers.
A failure alone does not authorize changing code or weakening acceptance criteria.

---

## 15.10 10 Accept Agent

Purpose:

```text
Assemble evidence and decide whether the work is eligible for acceptance under policy.
```

Possible outcomes:

```text
AUTO_ACCEPT_ELIGIBLE
HUMAN_APPROVAL_REQUIRED
REJECT
```

The agent must explain the outcome and cite evidence.

Human approval remains mandatory where delegation policy requires it.

---

# 16. Delegation policy

File:

```text
_band/policies/delegation.md
```

The policy must define five things for each relevant task category:

```text
Allowed actions
Forbidden actions
Required evidence
Escalation conditions
Human approval conditions
```

Conservative default:

### Autonomous by default

```text
file creation/modification within assigned scope
routine refactoring
generated tests
routine review-finding fixes
local verification
documentation directly implied by an accepted change
```

### Escalate

```text
ambiguity in What/Why
acceptance-criteria changes
domain-invariant changes
public API changes not in approved spec
architecture-boundary changes
security-policy changes
destructive database/data operations
production-impacting actions
repeated non-converging fixes
contradictory evidence
insufficient evidence
```

### Never silently do

```text
broaden scope
weaken acceptance criteria
delete constraints because they are inconvenient
overwrite another workstream's uncommitted changes
claim verification without running it
promote observed behavior to canonical specification
rewrite accepted specification to unblock implementation
```

---

# 17. Risk policy

File:

```text
_band/policies/risk.md
```

Risk classification must consider:

```text
reversibility
blast radius
external impact
data loss
security consequences
business consequences
```

Default:

```text
LOW
  autonomous + normal checks

MEDIUM
  autonomous + stronger verification

HIGH
  proposal + human approval

CRITICAL / IRREVERSIBLE
  human authority mandatory
```

Projects should customize this according to their domain.

Line count is not an adequate risk metric.

---

# 18. Verification policy

File:

```text
_band/policies/verification.md
```

The policy should map classes of claims to appropriate evidence.

Example:

```text
Type correctness
→ compiler/type checker

API behavior
→ integration/contract tests

Security invariant
→ security check + targeted tests

Performance claim
→ reproducible benchmark

Architecture boundary
→ static/architectural check where available

Formal mathematical property
→ formal proof where justified
```

The band must explicitly avoid claiming that one evidence source is universally strongest.

The evidence mechanism must fit the claim.

---

# 19. Human approval gates

Approval boundaries should be observable.

Minimum gates:

```text
G1  unresolved intent
G2  spec challenge escalation
G3  high-risk plan
G4  specification change proposal
G5  critical/high-risk review finding
G6  insufficient or conflicting verification evidence
G7  destructive/production action
G8  final acceptance where policy requires human approval
```

The implementation can use:

```text
marker files
CI requirements
shell scripts
branch protection
repository conventions
```

The important property is that a gate is explicit and enforceable where feasible.

---

# 20. Context assembly contract

The root `AGENTS.md` should instruct agents to assemble task context in approximately this order:

```text
1. root repository instructions
2. _band/policies/delegation.md
3. risk/verification policy as relevant
4. task intent
5. accepted specification
6. relevant engineering decisions
7. relevant skill references
8. active plan
9. relevant code
```

Agents must not assume that every document in the repository should be injected into every task.

The objective is **relevant context with explicit provenance**.

---

# 21. Skills manifest

File:

```text
.agents/band.local/skills/manifest.yaml
```

Purpose:

```text
explicitly declare Community Skills the project relies on as versioned dependencies
(like a package lockfile — source + pin + role — not vendored skill trees)
```

Discovery starting point:

```text
https://www.skills.sh/
```

Grill/Explore may propose **extra** related skills (ask first). Accepted extras become manifest pins in this file so later sessions in the same repo prepare and use them. Never `revision: latest`.

### Schema (v1)

```yaml
skills:
  wayfinder:
    source: mattpocock/skills          # owner/repo or full git URL
    revision: "v1.2.3"               # tag, branch, or 40-char SHA — required; never latest
    skill: wayfinder                 # CLI --skill; must exist at that revision
    role: explore-map                # band semantics (explore-map, intent-clarification, …)
    required: true                   # optional; prepare fails closed when true
```

Pin maps to the skills CLI as `source#revision` (`#` is the revision fragment; do not use `@` for versions).

Dual lock:

```text
.agents/band.local/skills/manifest.yaml  → authoritative human-reviewed pins
skills-lock.json (repo root)      → CLI install record; commit it
.agents/skills/                   → prepared bodies; gitignore by default; regenerate via prepare
```

**Cloud:** project agents must run `./band prepare` before roles that need Community Skills (do not rely on global installs). Optional documented escape: `--vendor` / `--copy` with committed `.agents/skills/` for environments that cannot prepare at session start — not the default.

### Skill Preparation

Provide:

```text
./band prepare
```

Implementation: `_band/skills/prepare-skills.sh`.

Behavior:

```text
1. read manifest.yaml
2. fail if revision missing or equals latest
3. for each entry: npx skills add "${source}#${revision}" --skill "${skill}" --agent cursor --yes
4. verify .agents/skills/<skill>/SKILL.md exists
5. print summary; exit non-zero on required failures
```

Agents must be instructed (via `AGENTS.md` / stage contracts) to run preparation before roles that need Community Skills.

Do not vendor Community Skill bodies into the product repo by default.

Avoid:

```text
latest
skills update
```

for critical engineering methods (bump pins deliberately in the manifest instead).

Band Protocol Files (`.agents/band/stages/*.md`, policies, templates, `_band/guide/`, `_band/spec/`) are **shipped by the band**. `_band/agents/*.md` are pointers. Community Skills are **prepared from pins**.

Stock docs-voice pin: `humanizer` from `blader/humanizer` (explicit revision in the manifest; never `latest`). Apply it only to the human-facing set (root `README.md`, `_band/guide/`, `_band/docs/demo/`). Stock agent-docs pin: `writing-for-agents` from `mattpocock/skills`. Apply it to specs and other machine-first Markdown. Thin pointers: `.cursor/rules/humanizer-docs-specs.mdc`, `.cursor/rules/writing-for-agents-machine-docs.mdc`, Spec-stage contracts. ADR 0017.

---

# 22. Decision memory

Path:

```text
_band/decisions/
```

Use simple ADR-style documents.

Each decision should ideally state:

```text
Context
Decision
Why
Alternatives
Consequences
Status
```

Decision records explain why constraints exist. They are not substitutes for the current specification.

---
