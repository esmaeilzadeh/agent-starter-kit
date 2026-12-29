<p align="center">
  <img src="docs/KARBAND-logo.png" alt="KARBAND agent starter kit logo" width="420">
</p>

# KARBAND Karband

KARBAND helps you delegate software work to AI agents while keeping control of what gets built and when it is accepted. It adds a shared workflow to your repository: clarify the request, agree on expected behavior, implement small tasks, review the changes, and collect evidence that they work.

You own the product decisions. Agents handle engineering work within the scope you approve. Decisions, specifications, and results live in versioned files so another session can pick up where the previous one stopped.

The kit keeps instructions, policies, templates, skills, and command-line tools in one independent Git checkout under your home directory. Projects opt in through small repository bindings. Cursor is the first-class runtime binding; [Codex stage skills](_band/docs/codex-integration.md) are also available. The installer and existing commands use the names **Karband**, `karband`, and `./band`.

[Get started](#install-karband) · [Stages](#how-work-moves-through-the-stages) · [Implementation loop](#inside-the-implementation-loop) · [Escalation](#when-an-agent-continues-consults-or-stops) · [Documentation](#documentation-index)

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

The agent first identifies the kind of request:

| Request | Route |
| --- | --- |
| **Feature** | Adds or changes expected behavior. Follow the feature flow below. |
| **Bug fix** | Record expected and observed behavior → reproduce → add a focused regression → fix → review → verify. If reproduction fails, gather more evidence. |
| **Investigation or review** | Answer the agreed question or report findings within the requested scope. |
| **Maintenance** | Improve structure while preserving behavior, using applicable checks. No new feature specification or invented failing test is needed. |

Mixed feature and bug requests use separate workstreams with explicit dependencies. Investigation or review findings that require code changes enter the appropriate route before implementation. See the [workflow policy](_band/policies/workflow.md).

A *workstream* is one bounded piece of work with its own branch, scope record, applicable specification links, and files under `work/<work-id>/`.

This is the **feature flow** with a task graph: a record of tasks, dependencies, allowed paths, and completion evidence. The dashed paths show a Spec Change interrupting implementation or verification.

```mermaid
---
config:
  markdownAutoWrap: false
  themeVariables:
    fontSize: 20px
  flowchart:
    wrappingWidth: 800
    minNodeWidth: 520
---
flowchart TD
    Clarify[Clarify the request; investigate when facts are missing] ==> Intent[Human approves intent]
    Intent -->|Request changes| Clarify
    Intent ==>|Approve| Spec[Define expected behavior]
    Spec ==> Challenge[Independently challenge the specification]
    Challenge -->|Findings| Spec
    Challenge ==>|Ready| Plan[Plan tasks and checks; independently review the plan]
    Plan ==> Build[Build, review, and integrate each task]
    Build ==>|All tasks integrated| Verify[Verify the combined result]
    Verify ==>|Evidence complete| Accept[Human accepts by default]
    Verify -->|Failure: diagnose and repair within scope| Build
    Build -.->|Contract must change| Change[Pause; propose Spec Change to the human]
    Verify -.->|Contract must change| Change
    Change -.->|Approved: revise artifacts and renew required reviews| Plan
    Change -.->|Keep current spec: valid path found| Build
    Change -.->|No valid path within the current spec| Blocked[Record blocker and wait]

    classDef default fill:#e8f0fe,stroke:#1e3a5f,stroke-width:3px,color:#122d4a,font-weight:bold
    classDef exception fill:#fff4df,stroke:#8a5000,stroke-width:3px,color:#633900,font-weight:bold
    class Change,Blocked exception
```

During clarification, you separately confirm the model plan. You then approve the complete intent and assumptions. Agents prepare the specification and plan from those decisions without routine reapproval. The plan review covers the specification, task graph, and test mapping before implementation.

| If work cannot follow the normal path | What happens |
| --- | --- |
| A product behavior choice is unresolved | Pause dependent work and ask you. Approval of a feature alone does not authorize every behavior choice. |
| Approved intent or the contract must change | Propose a **Spec Change** and await your decision. If approved, revise affected artifacts and obtain required reviews before resuming. If rejected, find a valid path within the current contract or record a blocker. |
| Verification fails | Diagnose first. Repair code that violates the contract, or repair faulty checks, test data, or environment within scope; then rerun verification. Changing acceptance criteria requires Spec Change. |
| Required access, an environment, or authority is unavailable | Record the blocker and seek the required input. Resume the affected checks when resolved. |

High-risk actions may also need your approval. Any explicit instruction to stop at an earlier stage remains binding.

| Stage | Purpose and result |
| --- | --- |
| **00 Explore** | Investigate missing facts and record evidence. Skip when evidence is sufficient. |
| **01 Grill** | Clarify goals, assumptions, and tradeoffs; prepare intent and the model plan for your decisions. |
| **02 Spec** | Define expected behavior, constraints, and acceptance criteria. |
| **03 Spec Challenge** | Independently find contradictions, missing cases, and unresolved decisions. |
| **04 Spec Change** | Propose a contract revision, its impact, and alternatives for your decision. Used only when needed. |
| **05 Plan** | Define tasks, dependencies, ownership, checks, and required evidence. |
| **06 Implement** | Produce code, tests, commits, and task results within scope. |
| **07 Review** | Independently review the exact candidate against the specification and project policy. |
| **08 Refactor** | Resolve findings through structural cleanup or defect repair; escalate contract changes. |
| **09 Verify** | Run checks on the combined result and record the exact commit verified. |
| **10 Accept** | Record the acceptance decision and evidence under project policy. |

With a task graph, Review and Refactor happen **inside each task**; they are not unconditional extra passes after all tasks integrate. Verify checks the combined result, followed by Accept. Spec Change is an interruption when needed. The [stage contracts](.agents/band/stages/) define each role.

## Inside the implementation loop

Each task is small enough to review as a unit. The task graph controls its order and dependencies, and the coordinator admits one committing writer at a time.

```mermaid
---
config:
  markdownAutoWrap: false
  themeVariables:
    fontSize: 20px
  flowchart:
    wrappingWidth: 800
    minNodeWidth: 520
---
flowchart TD
    Build[Build the next authorized task] ==> Candidate[Run checks and commit candidate]
    Candidate ==> Review[Independently review this exact candidate]
    Review -->|Findings| Resolve[Resolve findings or check failures]
    Resolve -->|Resolved within scope| Candidate
    Review ==>|Approved| Gate[Current approval and integration checks pass?]
    Gate -->|No| Resolve
    Gate ==>|Yes| Integrate[Integrate task and record evidence]
    Integrate ==>|Next task| Build
    Build -.->|Contract must change| Change[Pause; propose Spec Change to the human]
    Resolve -.->|Contract must change| Change
    Change -.->|Approved| Revise[Revise affected artifacts and renew required reviews]
    Revise -.->|Updated plan ready| Build
    Change -.->|Keep current spec| Resolve
    Resolve -.->|No valid path within the current spec| Blocked[Record blocker and wait]

    classDef default fill:#e8f0fe,stroke:#1e3a5f,stroke-width:3px,color:#122d4a,font-weight:bold
    classDef exception fill:#fff4df,stroke:#8a5000,stroke-width:3px,color:#633900,font-weight:bold
    class Change,Revise,Blocked exception
```

Inside Build, repeat **Red → Green → Refactor** for each behavioral slice: save a revision showing the expected behavior fail, make the smallest passing change, then simplify while checks stay green. For a reported bug, reproduce it before adding its regression test. Structural cleanup uses existing checks without inventing a failing behavior test.

Stage **08 Refactor** resolves findings according to their cause:

| Finding or failure | Response |
| --- | --- |
| Local structural problem | Refactor while preserving behavior and passing checks. |
| Defect against the accepted specification | Reproduce and repair through Red → Green. |
| Faulty check, fixture, environment, or stale evidence | Correct within scope and renew the required checks or review. |
| Contract change or unsafe ambiguity | Stop dependent work and escalate; contract changes require Spec Change. |
| Broader structural refactor | Record it for later coordinator handling. |

Every changed candidate needs fresh checks and independent review. The coordinator integrates only the current approved candidate with passing checks; a worker's claim that tests passed is insufficient. Unresolved findings, failed checks, and exhausted retries block or escalate the task. See the [canonical task loop](.agents/band/task-loop.md) and [evidence format](_band/docs/inner-loop-evidence.md).

## When an agent continues, consults, or stops

For consequential decisions, check human authority first, then missing facts, then confidence in the technical decision. Every path stays within authorized scope and required checks.

```mermaid
---
config:
  markdownAutoWrap: false
  themeVariables:
    fontSize: 20px
  flowchart:
    wrappingWidth: 800
    minNodeWidth: 520
---
flowchart TD
    Authority[Human authority or preference required?] -->|Yes| Human[Ask the human and wait]
    Authority ==>|No| Missing[Missing facts?]
    Missing -->|Yes| Investigate[Investigate, then reassess]
    Missing ==>|No| Confidence[Technical confidence above 90 percent?]
    Confidence ==>|Yes| Continue[Continue with required checks]
    Confidence -->|No| Consult[Consult the next configured model; then reassess]

    classDef default fill:#e8f0fe,stroke:#1e3a5f,stroke-width:3px,color:#122d4a,font-weight:bold
    classDef exception fill:#fff4df,stroke:#8a5000,stroke-width:3px,color:#633900,font-weight:bold
    class Human,Investigate,Consult exception
```

Investigation uses documentation, code inspection, reproduction, or experiments. If evidence cannot be obtained, record the limitation and ask for the access or decision needed to proceed.

For consequential technical judgment at **90% confidence or below**, consult the next distinct model or settings in the runtime's configured ladder. Record the assessment and actual settings; use each rung once for the same decision and evidence. Reassess after investigation or consultation, returning to investigation for new factual gaps. If the ladder is exhausted or unavailable and material uncertainty remains, ask the human.

That confidence is a subjective judgment, not a measured probability of correctness. Consultation cannot grant permission, change acceptance criteria, replace the assigned independent reviewer, or waive verification.

The default risk policy determines how much authority the agent has:

| Risk | Default handling |
| --- | --- |
| Low | Continue autonomously with normal checks. |
| Medium | Continue autonomously with stronger verification. |
| High | Prepare a proposal and obtain human approval. |
| Critical or irreversible | Human authority is mandatory. |

Risk depends on reversibility, blast radius, external impact, data loss, security, and business consequences. Projects should adapt these defaults to their domain. A short database command can carry more risk than a large documentation change.

Scope changes, destructive data operations, production-impacting actions, contradictory evidence, and repeated fixes that do not converge are escalation triggers. See [delegation](_band/policies/delegation.md), [risk](_band/policies/risk.md), and [model-confidence escalation](_band/policies/workflow.md#model-confidence-escalation) for the full rules.

## Install Karband

Use the [latest stable Karband release](https://github.com/esmaeilzadeh/agent-starter-kit/releases/latest) to receive security fixes. For a reproducible install, pin the exact release you reviewed.

### Debian and Ubuntu

Download `karband_<version>_amd64.deb` for x86-64 systems from the [GitHub Releases page](https://github.com/esmaeilzadeh/agent-starter-kit/releases). In a directory containing that one Karband package, run:

```bash
sudo apt install ./karband_*_amd64.deb
karband --version
```

Each release tag builds and tests this package in CI. It includes only the
runtime scripts, skills, defaults, and a private Python 3.12 interpreter, with a fresh Git snapshot;
tests, product specs, and source development history are excluded. Installation
seeds the shared checkout from the package without downloading the source tree.
To rerun the package checks locally, run
`bash .github/scripts/test-deb.sh /path/to/karband_<version>_amd64.deb`.
The suite extracts the package into a temporary home and calls its commands from
disposable Git clients, including project defaults and workstream model overrides.
The package does not depend on the system Python version and does not replace
`/usr/bin/python3`. Its interpreter lives in `/usr/lib/karband/python/`; the shared
checkout points to it from the sibling `python` symlink. Karband commands and their
child processes put this interpreter first on `PATH`. Configure client checks
with an explicit project interpreter (for example `.venv/bin/python`) when needed.
`release-source-commit` in that checkout records the original tagged source SHA;
the runtime snapshot has its own commit SHA.

Run the following in each clone or worktree of your app.

```bash
cd /path/to/your/app
karband
# Confirm the install, then establish trust in your terminal:
karband trust
```

`karband` prompts before binding a repository. The shared Git checkout lives at `${XDG_DATA_HOME:-~/.local/share}/karband/band/`; defaults and scripts stay there. Installing Karband on the system does not activate it in other repositories. Commit the binding (`.band/binding.json`), instructions, native adapters, project settings, and work records. [Remove previously tracked kit files](_band/docs/client-security.md#remove-previously-tracked-band-files)

Fresh installs and upgrades add a required workflow pointer to `AGENTS.md`, an existing `AGENTS.override.md`, and `.claude/rules/karband.md`. These repository instructions start the workflow in Codex, OpenCode, Cursor, and Claude Code. Cursor and Codex startup hooks also load the shared workflow and check write access. See [session startup](_band/docs/client-security.md#session-hooks).

### Upgrade a project

If v2.1.1 was left unconfigured by its Python dependency, install the corrected
package with `sudo apt install --fix-broken ./karband_<version>_amd64.deb`.

Install the newer `.deb` with APT, then run `/usr/bin/karband update` once to update the shared checkout from its bundled Git release, without network access. Future sessions in all bound projects use that installation. Restart existing sessions after an update. Updates refuse a modified or in-use shared checkout.

Run `karband upgrade` inside an older project to migrate its copied runtime to small bindings. It removes only verified stock/owned files and preserves project settings and modified leftovers. `karband upgrade --dry-run` previews the scope; `karband upgrade --prepare` also prepares pinned Community Skills. `karband unbind` removes managed bindings while retaining customizations and work records.

For a project installed with the older Git-based upgrader, run `/usr/bin/karband upgrade` once from the project root. This uses the packaged launcher even if an older `karband` is earlier on your `PATH`. Run `karband trust` again if the launcher reports a changed project identity.

<details>
<summary>Install on other platforms from a reviewed Git release</summary>

Use a terminal with Bash, Git, Python 3.10+, and rsync:

```bash
(
  set -euo pipefail
  tag="v2.3.0"
  sha="$(git ls-remote https://github.com/esmaeilzadeh/agent-starter-kit.git "refs/tags/$tag^{}" | cut -f1)"
  [[ "$sha" =~ ^[0-9a-f]{40}$ ]] || { echo "Could not resolve release $tag" >&2; exit 1; }
  installer="$(mktemp)" || exit
  trap 'rm -f "$installer"' EXIT
  curl -fsSLo "$installer" "https://raw.githubusercontent.com/esmaeilzadeh/agent-starter-kit/$sha/karband" &&
    bash "$installer" self-install --ref "$sha" --expected-commit "$sha"
)
```

The installer creates the reviewed shared Git checkout under your home directory. Run `karband` and confirm in each project. To use a specific reviewed revision, install from a separate checkout:

```bash
# Review the source at the full commit SHA you trust before running it.
git clone https://github.com/esmaeilzadeh/agent-starter-kit.git /tmp/karband-source
git -C /tmp/karband-source checkout --detach <reviewed-full-commit>
git -C /tmp/karband-source rev-parse HEAD
/tmp/karband-source/karband self-install \
  --source https://github.com/esmaeilzadeh/agent-starter-kit.git \
  --ref <reviewed-full-commit> --expected-commit <reviewed-full-commit>
```

Compare the printed revision with the one you reviewed through a trusted channel before running `karband`. The first launch relies on your trust in that reviewed launcher. For Git installations, update with `karband update --source <git-url> --ref <reviewed-full-commit> --expected-commit <reviewed-full-commit>`. Roll back by installing an earlier reviewed commit the same way. You can explicitly bind a project with `karband install --skip-prepare /path/to/your/app`.

See [client acquisition and security](_band/docs/client-security.md) for recovery and upgrades.

</details>

## Start here

For development of Karband itself, start with [AGENTS.md](AGENTS.md). First install and bind this source repository with the installed launcher using `karband install --skip-prepare "$PWD"`; then use `karband session` and load stages with `karband stage <name>`. The [historical source workflow checklist](_band/docs/source-workflow.md) records the former frozen-kit process. Use the [end-to-end demo](_band/docs/demo/end-to-end-plan.md) to walk through a client workstream.

In a bound repository:

```bash
karband session
karband check-clean
karband sync
```

Community skills are optional and user-managed. Review their source and content before installing them independently. Official sources and passing scans can still contain harmful instructions.
`karband sync` refreshes small native adapters, including role/model metadata.
Shared workflow bodies are loaded on demand; refresh adapters after changing
project model mappings or shared native model defaults. Existing `./band` callers
use a small forwarding script that prints installation instructions if Karband
is unavailable on `PATH`.

Each project can customize the shared defaults in `.agents/band.local/`:

| File | Project customization |
| --- | --- |
| `session.md` | Additional session/flow instructions; shared requirements remain in force. |
| `stages/<stage>.md` | Stage/skill overlay appended when `karband stage <stage>` loads. |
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
Shared updates preserve these files. For feature work, `karband start-work <id>`
creates a scaffold from the integration branch. See [request routes](_band/policies/workflow.md#request-route-gate).

In Cursor, `/00-explore` investigates knowledge gaps; `/01-grill` clarifies or challenges goals, assumptions, and tradeoffs. Use either or both as needed. In Codex, use `$band-00-explore` or `$band-01-grill`; see [Codex integration](_band/docs/codex-integration.md). Report a bug with its reproduction steps and expected behavior so it enters the repair path. For investigation, review, or maintenance, state the question or deliverable and the boundaries to preserve.

The optional `./band setup` tracker and MCP wizard is **human-only** and requires a terminal. Agents must not run it. Cursor's `/off-path` changes the workflow for the current chat only; request classification and bug reproduction still apply.

## Repository map

| Path | Purpose |
| --- | --- |
| `README.md` | Human introduction and starting points. |
| `AGENTS.md` | Source-repository instructions and workflow pointers. |
| `CONTEXT.md` | The kit's vocabulary. |
| `band` | Repository command dispatcher. |
| `.agents/band/` | Canonical stages, bindings, and verification protocol. |
| `.agents/band.local/` | Project overlays, including the pinned skills manifest. |
| `_band/` | Guide, Build Spec, policies, templates, scripts, and kit documentation. |
| `specs/` | Product and workstream specifications. |
| `work/<work-id>/` | Intent, plan, decisions, and evidence for one workstream. |
| `.cursor/` | Cursor projections generated from the protocol. |

Your product code and documentation stay in their usual locations. See [kit layout](_band/README.md) and [owned paths](_band/OWNED-PATHS.md) before customizing files that upgrades may refresh.

When developing the kit itself, use the [Karband source development instructions in AGENTS.md](AGENTS.md#karband-source-development).

## Releasing the kit

Every source update published to `main` includes a new annotated `vMAJOR.MINOR.PATCH` tag. **Package Karband release** builds and tests a `.deb` from the exact tagged commit and attaches it to the GitHub Release. **Pin release in README** updates the Git fallback pin on `main` and `develop`. Its automatic README-only commits do not need another release tag.

1. Verify and merge the release changes into `develop` and `main`, then annotate the `main` commit with the next unused version: `git tag -a "$tag" -m "Release $tag"`.
2. Push both branches and the tag together with `git push --atomic origin main develop "refs/tags/$tag"`.
3. Wait for both workflows to pass, then pull both branches. Verify the published package with the README installation and project upgrade steps.

## Quick commands

Run `./band --help` for commands and flags. `karband` is the PATH launcher; `./band` is the dispatcher inside an installed repository.

| Command | Purpose |
| --- | --- |
| `./band access-check` | Check required workspace write access. |
| `./band check-clean` | Check for uncommitted work before starting. |
| `./band start-work <work-id>` | Create `agent/<work-id>` from `develop` and seed its work files. |
| `./band check-workstream <work-id>` | Check workstream preconditions. |
| `./band status` | Show live and archived workstreams, plus committed later-work cards. |
| `./band verify` | Execute the verification plan and report the commit SHA. |
| `./band record-result …` | Record workstream provenance; requires `--commit-sha`. |
| `./band record-run …` | Record experiment provenance; the SHA must be `HEAD`. |
| `./band refs` | Look up numeric workflow references and migrate history explicitly. |
| `./band prepare` | Show guidance for independently managing Community Skills. |
| `./band sync` | Regenerate runtime projections. |
| `karband install <repo>` | Explicitly bind a repository to the shared installation. |
| `karband upgrade [--prepare]` | Refresh or migrate repository bindings; preserve project overrides. |
| `./band setup` | Run the human-only tracker and MCP wizard. |

Optional shell completion: `karband completion-install`. Use `./band completion bash` or `./band completion zsh` to print the snippet for inspection. `sta<Tab>` matches both `start-work` and `status`; `start<Tab>` selects `start-work`.

## Documentation index

- [End-to-end demo](_band/docs/demo/end-to-end-plan.md): a guided workstream.
- [Guide](_band/guide/README.md): ownership, workflow, evidence, and governance.
- [Build Spec](_band/spec/README.md): the kit's implementation contract; this repository ships phases 1 and 2.
- [Guide to Spec map](_band/MAPPING.md): how the conceptual and implementation documents correspond.
- [Domain vocabulary](CONTEXT.md): definitions used throughout the kit.
- [Workflow references](_band/docs/workflow-references.md): numeric lookup and explicit history migration.
- [Owned paths and upgrades](_band/OWNED-PATHS.md): what belongs to the kit and what belongs to your project.
- [Client security](_band/docs/client-security.md): acquisition, credentials, recovery, and verification privacy.
- [Architecture decisions](_band/docs/adr/): why the kit works this way.
- [Issue tracker setup](_band/docs/agents/issue-tracker.md): the tracker used by this kit repository.
