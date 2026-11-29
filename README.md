<p align="center">
  <img src="docs/KARBAND-logo.png" alt="KARBAND agent starter kit logo" width="420">
</p>

# KARBAND Agent Starter Kit

KARBAND helps you delegate software work to AI agents while keeping control of what gets built and when it is accepted. It adds a shared workflow to your repository: clarify the request, agree on expected behavior, implement small tasks, review the changes, and collect evidence that they work.

You own the product decisions. Agents handle engineering work within the scope you approve. Decisions, specifications, and results live in versioned files so another session can pick up where the previous one stopped.

The kit keeps instructions, policies, templates, skills, and command-line tools in one independent Git checkout under your home directory. Projects opt in through small repository bindings. Cursor is the first-class runtime binding; [Codex stage skills](_ask/docs/codex-integration.md) are also available. The installer and existing commands use the names **AskIt**, `askit`, and `./ask`.

[Get started](#install-askit) · [Stages](#how-work-moves-through-the-stages) · [Implementation loop](#inside-the-implementation-loop) · [Escalation](#when-an-agent-continues-consults-or-stops) · [Documentation](#documentation-index)

## How this helps build more reliable software

An agent can write working code for the wrong requirement. It can also miss a defect in its own work, lose an earlier decision between sessions, or quietly change a requirement to make a test pass. KARBAND puts a check at each of those points.

| What can go wrong | How the kit addresses it |
| --- | --- |
| A vague request becomes the wrong feature. | Grill makes the goal and assumptions explicit; you approve the complete intent before feature implementation. |
| The specification overlooks an important case. | An independent Spec Challenge looks for contradictions, counterexamples, and gaps in acceptance criteria. |
| A change passes review, then changes again. | Task reviews are tied to an exact candidate commit. Editing that candidate requires fresh checks and review. |
| An agent says the work passes without useful evidence. | Verification executes the configured checks and records the commit they apply to. An empty mandatory check plan fails. |
| A fix grows into an unapproved redesign. | Scope changes go through Spec Change; broader cleanup is parked for later. |
| A new session loses the reason behind a decision. | Workstream files, task evidence, and Git milestones retain the decisions and progress. |

For example, “let customers cancel orders” leaves important questions open. Can they cancel after dispatch? What happens if cancellation and dispatch happen together? Grill surfaces those decisions for you; Spec records the approved answers and their consequences. Approving cancellation alone does not authorize an agent to choose a cancellation deadline. Challenge tests the interpretation. Implementation and verification then check the accepted behavior. If a different cancellation rule becomes necessary, that returns to you as a proposed change.

These controls help expose mistakes and make changes easier to review and recover. Their value still depends on the quality of the requirements, checks, and human decisions; passing the workflow does not guarantee defect-free software.

## How work moves through the stages

The agent first identifies the kind of request. A **feature** adds or changes expected behavior. A **bug fix** repairs a violation of an existing expectation and starts by reproducing the reported fault. A request containing both is split into separate workstreams with explicit dependencies.

**Investigation, review, and maintenance** start from the requested question or deliverable and its boundaries. Investigation gathers evidence; review reports findings; behavior-preserving maintenance improves structure while retaining the existing contract. They do not need an invented behavior change or failing test. Use the relevant stages and checks for that outcome; findings that call for a feature or bug fix enter the corresponding route before implementation.

A *workstream* is one bounded piece of work with its own branch, scope record, applicable specification links, and files under `work/<work-id>/`.

The diagram shows the feature path with an active task graph. A task graph records the implementation tasks, their dependencies, allowed paths, and completion evidence.

```mermaid
flowchart TD
    Request[Feature request] --> Gaps{Knowledge gaps to investigate?}
    Gaps -->|Yes| Explore[00 Explore: gather evidence]
    Gaps -->|No| Grill[01 Grill: clarify goals and decisions]
    Explore --> Grill
    Grill --> Intent{Human approves intent}
    Intent -->|Request changes| Grill
    Intent -->|Approve| Spec[02 Spec: define expected behavior]
    Spec -->|Unresolved behavior choice| Clarify[Human resolves the choice]
    Clarify -->|Within approved intent| Spec
    Clarify -->|Intent must change| Change
    Spec --> Challenge[03 Spec Challenge: test the assumptions]
    Challenge -->|Ready| Plan[05 Plan: divide work into tasks]
    Challenge -->|Meaning must change| Change[04 Spec Change: propose a revision]
    Change --> Decision{Human decides}
    Decision -->|Approve revision| Spec
    Decision -->|Keep current contract| Reassess[Reassess a path within current scope]
    Plan --> Implement[06 Implement: task loop with 07 Review and 08 finding resolution]
    Implement -->|Contract conflict| Change
    Implement -->|All tasks integrated| Verify[09 Verify: check the combined result]
    Verify -->|Evidence complete| Accept[10 Accept: human acceptance by default]
    Verify -->|Failure| Diagnose[Diagnose the failure]
    Diagnose -->|Implementation violates contract| Implement
    Diagnose -->|Check, test data, or environment fault| Repair[Repair verification within scope]
    Repair --> Verify
    Diagnose -->|Acceptance criterion or contract must change| Change
    Diagnose -->|Unavailable environment or unresolved authority| Blocked[Record blocker and seek required input]
    Blocked -->|Resolved| Verify
```

| Stage | What it answers | What it leaves behind |
| --- | --- | --- |
| **00 Explore** | Are there knowledge gaps we need to investigate? | Evidence about the existing system, technologies, constraints, prior solutions, and documentation or web sources; an exploration map and a handoff to Intent. Skip when the evidence is sufficient. |
| **01 Grill** | Are there goals, assumptions, or tradeoffs we need to clarify or challenge? | The complete intent for your approval, plus the workstream's model plan. |
| **02 Spec** | Exactly what should the software do? | A specification with behavior, constraints, and acceptance criteria. |
| **03 Spec Challenge** | Does that specification actually express the intended problem? | Independent findings, including counterexamples and unresolved decisions. |
| **04 Spec Change** | Does new evidence require a different contract? | A proposed change, its impact, and a human decision. This is an interrupt when needed. |
| **05 Plan** | What tasks deliver the specification, and how will each be checked? | A plan with dependencies, ownership, and required evidence. |
| **06 Implement** | Can the agent build the agreed behavior within its assigned scope? | Code, tests, commits, and task results. |
| **07 Review** | Does the current candidate meet the specification and project policy? | Independent findings tied to that candidate. |
| **08 Refactor** | How should valid review findings be resolved? | Structural refactoring or defect repair with fresh checks, or escalation to Spec Change. |
| **09 Verify** | What evidence supports the combined result? | Executed checks and the exact commit they verified; failures diagnosed before choosing a repair or escalation. |
| **10 Accept** | Is the work eligible to close under the project's policy? | An acceptance decision with its evidence. |

With an active task graph, Review and Refactor happen **inside each implementation task**. They are not repeated as unconditional outer passes after every task has integrated. Aggregate Verify and Accept still follow. The [stage contracts](.agents/ask/stages/) define each role.

Explore gathers evidence; Grill uses questions to sharpen decisions. An unclear destination may require either or both: investigate when facts are missing, and clarify or challenge what you want and why when decisions remain open.

On the default feature path, you approve the complete intent and later accept the finished work. Agents prepare the intervening artifacts and may derive details supported by that intent and its approved assumptions. They must bring unresolved behavior choices back to you before proceeding with dependent work; choosing among materially different product behaviors is not authorized elaboration. If the answer changes approved intent or an established contract, it goes through Spec Change. Changed scope and high-risk actions can also require additional human input. An explicit instruction to stop at an earlier stage remains binding.

A reproduced bug follows a shorter path: record the expected and observed behavior, reproduce the fault, add a focused regression, make the smallest fix, review it, and verify it. It reuses the existing contract. If the bug cannot be reproduced, the agent records what it tried and gathers more evidence. See the [workflow policy](_ask/policies/workflow.md).

## Inside the implementation loop

Each task is small enough to review as a unit. The task graph controls its order and dependencies, and the coordinator admits one committing writer at a time.

```mermaid
flowchart TD
    Task[Take the next authorized task] --> Red[Red: capture the failing behavior at a saved revision]
    Red --> Green[Green: make the smallest change that passes]
    Green --> Refactor[Refactor: simplify while checks stay green]
    Refactor --> Slices{More behavioral slices?}
    Slices -->|Yes| Red
    Slices -->|No| Candidate[Run applicable checks and commit candidate]
    Candidate --> Review[Independent review of this exact candidate]
    Review -->|Local structural finding| Refactor
    Review -->|Defect against the accepted spec| Red
    Review -->|Contract change or unsafe ambiguity| Escalate[Stop and escalate]
    Review -->|Approved| Gate{Current approval and integration checks pass?}
    Gate -->|No| Block[Block or correct within retry limits]
    Block -->|Correction authorized| Red
    Gate -->|Yes| Integrate[Integrate task and publish evidence]
    Integrate --> Next[Continue to the next task]
```

**Red → Green → Refactor** means first showing the expected behavior fail, then implementing it, then improving the code without changing the behavior. For a reported bug, reproduction comes before its regression test. Purely structural cleanup keeps existing checks green; it does not need an invented failing behavior test.

Stage **08 Refactor** resolves review findings. Its structural-refactoring route uses the behavior-preserving TDD Refactor step shown above. A defect against the accepted specification returns to Red → Green for repair; correcting an incorrect cancellation rule is a defect repair. A required change to the specification enters Spec Change. Each changed candidate needs fresh checks and review. A broader structural refactor is recorded for later coordinator handling.

Every changed candidate loses its previous approval. The coordinator integrates only the current approved candidate with passing checks; a worker's claim that tests passed is insufficient. Failed checks, unresolved findings, or exhausted retries block or escalate the task. See the [canonical task loop](.agents/ask/task-loop.md) and [evidence format](_ask/docs/inner-loop-evidence.md).

## When an agent continues, consults, or stops

Route uncertainty by what is missing: facts need investigation, technical judgment may benefit from consultation, and preferences or authority need the human. Confidence supports that routing; it does not replace evidence or authorization.

```mermaid
flowchart TD
    Decision[Consequential decision] --> Authority{Requires human authority or preference?}
    Authority -->|Yes| Human[Present evidence and choices; wait for the decision]
    Authority -->|No| Missing{What is missing?}
    Missing -->|Facts| Investigate[Read docs, inspect code, reproduce, or experiment]
    Investigate --> Evidence{Enough evidence gathered?}
    Evidence -->|Yes| Decision
    Evidence -->|No, further investigation possible| Investigate
    Evidence -->|No, blocked| Human
    Missing -->|Technical judgment| Confidence{Confidence above 90 percent?}
    Missing -->|Nothing material| Continue
    Confidence -->|Yes| Continue[Continue within authorized scope and required checks]
    Confidence -->|No| Rung{Another configured model rung available?}
    Rung -->|Yes| Consult[Consult the next distinct model or settings once]
    Consult --> Record[Record assessment and actual model settings]
    Record --> Decision
    Rung -->|No| Human
```

The agent first gathers relevant evidence within the authorized scope. A missing fact calls for documentation, code inspection, reproduction, or an experiment; another assessment of the same incomplete evidence may leave that gap untouched. If evidence cannot be obtained, the agent records the limitation and seeks the access or decision needed to proceed.

For consequential technical judgment that remains uncertain, the kit uses the active runtime's configured model ladder. At **90% confidence or below**, the agent consults the next distinct model or settings before escalating unresolved technical uncertainty to you. It checks availability, records the assessment, and does not repeat a rung for the same decision and evidence. New factual gaps return to investigation. If the ladder is exhausted or unavailable and material uncertainty remains, it asks you.

That confidence is a subjective judgment, not a measured probability of correctness. Consultation cannot grant permission, change acceptance criteria, replace the assigned independent reviewer, or waive verification.

The default risk policy determines how much authority the agent has:

| Risk | Default handling |
| --- | --- |
| Low | Continue autonomously with normal checks. |
| Medium | Continue autonomously with stronger verification. |
| High | Prepare a proposal and obtain human approval. |
| Critical or irreversible | Human authority is mandatory. |

Risk depends on reversibility, blast radius, external impact, data loss, security, and business consequences. Projects should adapt these defaults to their domain. A short database command can carry more risk than a large documentation change.

Scope changes, destructive data operations, production-impacting actions, contradictory evidence, and repeated fixes that do not converge are escalation triggers. See [delegation](_ask/policies/delegation.md), [risk](_ask/policies/risk.md), and [model-confidence escalation](_ask/policies/workflow.md#model-confidence-escalation) for the full rules.

## Install AskIt

### Debian and Ubuntu

Download `askit_<version>_amd64.deb` for x86-64 systems from the [GitHub Releases page](https://github.com/esmaeilzadeh/agent-starter-kit/releases). In a directory containing that one AskIt package, run:

```bash
sudo apt install ./askit_*_amd64.deb
askit --version
```

Each release tag builds and tests this package in CI. It includes only the
runtime scripts, skills, defaults, and a private Python 3.12 interpreter, with a fresh Git snapshot;
tests, product specs, and source development history are excluded. Installation
seeds the shared checkout from the package without downloading the source tree.
The package does not depend on the system Python version and does not replace
`/usr/bin/python3`. Its interpreter lives in `/usr/lib/askit/python/`; the shared
checkout points to it from the sibling `python` symlink. AskIt commands and their
child processes put this interpreter first on `PATH`. Configure client checks
with an explicit project interpreter (for example `.venv/bin/python`) when needed.
`release-source-commit` in that checkout records the original tagged source SHA;
the runtime snapshot has its own commit SHA.

Run the following in each clone or worktree of your app.

```bash
cd /path/to/your/app
askit
# Confirm the install, then establish trust in your terminal:
askit trust
```

`askit` prompts before binding a repository. The shared Git checkout lives at `${XDG_DATA_HOME:-~/.local/share}/askit/kit/`; defaults and scripts stay there. Installing AskIt on the system does not activate it in other repositories. Commit the binding (`.ask/binding.json`), instructions, native adapters, project settings, and work records. [Remove previously tracked kit files](_ask/docs/client-security.md#remove-previously-tracked-kit-files)

Fresh installs and upgrades add a required workflow pointer to `AGENTS.md`, an existing `AGENTS.override.md`, and `.claude/rules/askit.md`. These repository instructions start the workflow in Codex, OpenCode, Cursor, and Claude Code. Cursor and Codex startup hooks also load the shared workflow and check write access. See [session startup](_ask/docs/client-security.md#session-hooks).

### Upgrade a project

If v2.1.1 was left unconfigured by its Python dependency, install the corrected
package with `sudo apt install --fix-broken ./askit_<version>_amd64.deb`.

Install the newer `.deb` with APT, then run `/usr/bin/askit update` once to update the shared checkout from its bundled Git release, without network access. Future sessions in all bound projects use that installation. Restart existing sessions after an update. Updates refuse a modified or in-use shared checkout.

Run `askit upgrade` inside an older project to migrate its copied runtime to small bindings. It removes only verified stock/owned files and preserves project settings and modified leftovers. `askit upgrade --dry-run` previews the scope; `askit upgrade --prepare` also prepares pinned Community Skills. `askit unbind` removes managed bindings while retaining customizations and work records.

For a project installed with the older Git-based upgrader, run `/usr/bin/askit upgrade` once from the project root. This uses the packaged launcher even if an older `askit` is earlier on your `PATH`. Run `askit trust` again if the launcher reports a changed project identity.

<details>
<summary>Install on other platforms from a reviewed Git release</summary>

Use a terminal with Bash, Git, Python 3.10+, and rsync:

```bash
(
  set -euo pipefail
  tag="v2.1.4"
  sha="$(git ls-remote https://github.com/esmaeilzadeh/agent-starter-kit.git "refs/tags/$tag^{}" | cut -f1)"
  [[ "$sha" =~ ^[0-9a-f]{40}$ ]] || { echo "Could not resolve release $tag" >&2; exit 1; }
  installer="$(mktemp)" || exit
  trap 'rm -f "$installer"' EXIT
  curl -fsSLo "$installer" "https://raw.githubusercontent.com/esmaeilzadeh/agent-starter-kit/$sha/askit" &&
    bash "$installer" self-install --ref "$sha" --expected-commit "$sha"
)
```

The installer creates the reviewed shared Git checkout under your home directory. Run `askit` and confirm in each project. To use a specific reviewed revision, install from a separate checkout:

```bash
# Review the source at the full commit SHA you trust before running it.
git clone https://github.com/esmaeilzadeh/agent-starter-kit.git /tmp/askit-source
git -C /tmp/askit-source checkout --detach <reviewed-full-commit>
git -C /tmp/askit-source rev-parse HEAD
/tmp/askit-source/askit self-install \
  --source https://github.com/esmaeilzadeh/agent-starter-kit.git \
  --ref <reviewed-full-commit> --expected-commit <reviewed-full-commit>
```

Compare the printed revision with the one you reviewed through a trusted channel before running `askit`. The first launch relies on your trust in that reviewed launcher. For Git installations, update with `askit update --source <git-url> --ref <reviewed-full-commit> --expected-commit <reviewed-full-commit>`. Roll back by installing an earlier reviewed commit the same way. You can explicitly bind a project with `askit install --skip-prepare /path/to/your/app`.

See [client acquisition and security](_ask/docs/client-security.md) for recovery and upgrades.

</details>

## Start here

For development of AskIt itself, start with [AGENTS.md](AGENTS.md). It keeps the source rules short and links the [optional frozen-kit workflow checklist](_ask/docs/source-workflow.md). Use the [end-to-end demo](_ask/docs/demo/end-to-end-plan.md) to walk through a client workstream.

In a bound repository:

```bash
askit session
askit check-clean
askit prepare
askit sync
```

`askit prepare` prepares the pinned Community Skills selected by that project.
`askit sync` refreshes small native adapters, including role/model metadata.
Shared workflow bodies are loaded on demand; refresh adapters after changing
project model mappings or shared native model defaults. Existing `./ask` callers
use a small forwarding script that prints installation instructions if AskIt
is unavailable on `PATH`.

Each project can customize the shared defaults in `.agents/ask.local/`:

| File | Project customization |
| --- | --- |
| `session.md` | Additional session/flow instructions; shared requirements remain in force. |
| `stages/<stage>.md` | Stage/skill overlay appended when `askit stage <stage>` loads. |
| `policies/<name>.md` | Additional project policy instructions alongside the shared policy. |
| `skills/<name>/SKILL.md` | Project skill; matching kit names append to the shared skill body. |
| `bindings/models.yaml` | Role/stage model settings and reasoning effort, using the existing overlay format. |
| `skills/manifest.yaml` | Pinned Community Skills selected for this project. |
| `verification/presets/<name>.yaml` | Project verification preset override. |

For example, one project's `bindings/models.yaml` can contain:

```yaml
codex:
  roles:
    thinking: gpt-6.1-sol
  07-review: gpt-6-astra
```

Project settings and `work/<id>/models.yaml` retain their existing precedence.
Shared updates preserve these files. For feature work, `askit start-work <id>`
creates a scaffold from the integration branch. See [request routes](_ask/policies/workflow.md#request-route-gate).

In Cursor, `/00-explore` investigates knowledge gaps; `/01-grill` clarifies or challenges goals, assumptions, and tradeoffs. Use either or both as needed. In Codex, use `$kit-00-explore` or `$kit-01-grill`; see [Codex integration](_ask/docs/codex-integration.md). Report a bug with its reproduction steps and expected behavior so it enters the repair path. For investigation, review, or maintenance, state the question or deliverable and the boundaries to preserve.

The optional `./ask setup` tracker and MCP wizard is **human-only** and requires a terminal. Agents must not run it. Cursor's `/off-path` changes the workflow for the current chat only; request classification and bug reproduction still apply.

## Repository map

| Path | Purpose |
| --- | --- |
| `README.md` | Human introduction and starting points. |
| `AGENTS.md` | Source-repository instructions and workflow pointers. |
| `CONTEXT.md` | The kit's vocabulary. |
| `ask` | Repository command dispatcher. |
| `.agents/ask/` | Canonical stages, bindings, and verification protocol. |
| `.agents/ask.local/` | Project overlays, including the pinned skills manifest. |
| `_ask/` | Guide, Build Spec, policies, templates, scripts, and kit documentation. |
| `specs/` | Product and workstream specifications. |
| `work/<work-id>/` | Intent, plan, decisions, and evidence for one workstream. |
| `.cursor/` | Cursor projections generated from the protocol. |

Your product code and documentation stay in their usual locations. See [kit layout](_ask/README.md) and [owned paths](_ask/OWNED-PATHS.md) before customizing files that upgrades may refresh.

When developing the kit itself, keep its workflow disabled unless you use a separate frozen copy pinned to an exact commit. The [self-development rule in AGENTS.md](AGENTS.md#highest-priority-kit-rule-self-development) explains that boundary.

## Releasing the kit

Every source update published to `main` includes a new annotated `vMAJOR.MINOR.PATCH` tag. **Package AskIt release** builds and tests a `.deb` from the exact tagged commit and attaches it to the GitHub Release. **Pin release in README** updates the Git fallback pin on `main` and `develop`. Its automatic README-only commits do not need another release tag.

1. Verify and merge the release changes into `develop` and `main`, then annotate the `main` commit with the next unused version: `git tag -a "$tag" -m "Release $tag"`.
2. Push both branches and the tag together with `git push --atomic origin main develop "refs/tags/$tag"`.
3. Wait for both workflows to pass, then pull both branches. Verify the published package with the README installation and project upgrade steps.

## Quick commands

Run `./ask --help` for commands and flags. `askit` is the PATH launcher; `./ask` is the dispatcher inside an installed repository.

| Command | Purpose |
| --- | --- |
| `./ask access-check` | Check required workspace write access. |
| `./ask check-clean` | Check for uncommitted work before starting. |
| `./ask start-work <work-id>` | Create `agent/<work-id>` from `develop` and seed its work files. |
| `./ask check-workstream <work-id>` | Check workstream preconditions. |
| `./ask status` | Show live and archived workstreams, plus committed later-work cards. |
| `./ask verify` | Execute the verification plan and report the commit SHA. |
| `./ask record-result …` | Record workstream provenance; requires `--commit-sha`. |
| `./ask record-run …` | Record experiment provenance; the SHA must be `HEAD`. |
| `./ask refs` | Look up numeric workflow references and migrate history explicitly. |
| `./ask prepare` | Install pinned Community Skills. |
| `./ask sync` | Regenerate runtime projections. |
| `askit install <repo>` | Explicitly bind a repository to the shared installation. |
| `askit upgrade [--prepare]` | Refresh or migrate repository bindings; preserve project overrides. |
| `./ask setup` | Run the human-only tracker and MCP wizard. |

Optional shell completion: `askit completion-install`. Use `./ask completion bash` or `./ask completion zsh` to print the snippet for inspection. `sta<Tab>` matches both `start-work` and `status`; `start<Tab>` selects `start-work`.

## Documentation index

- [End-to-end demo](_ask/docs/demo/end-to-end-plan.md): a guided workstream.
- [Guide](_ask/guide/README.md): ownership, workflow, evidence, and governance.
- [Build Spec](_ask/spec/README.md): the kit's implementation contract; this repository ships phases 1 and 2.
- [Guide to Spec map](_ask/MAPPING.md): how the conceptual and implementation documents correspond.
- [Domain vocabulary](CONTEXT.md): definitions used throughout the kit.
- [Workflow references](_ask/docs/workflow-references.md): numeric lookup and explicit history migration.
- [Owned paths and upgrades](_ask/OWNED-PATHS.md): what belongs to the kit and what belongs to your project.
- [Client security](_ask/docs/client-security.md): acquisition, credentials, recovery, and verification privacy.
- [Architecture decisions](_ask/docs/adr/): why the kit works this way.
- [Issue tracker setup](_ask/docs/agents/issue-tracker.md): the tracker used by this kit repository.
