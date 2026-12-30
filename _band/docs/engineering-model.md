# Engineering Model

The required `work/<work-id>/engineering-model.json` organizes intent,
requirements, scenarios, decisions and work. Specifications/test plans remain
canonical for behavior/assertions; existing traceability remains authoritative
for execution and completion. A declared `done` task is not execution evidence.

`./band start-work <work-id>` creates a v2 seed model. Grill fills its purpose,
decisions and assumptions; Spec adds canonical requirement references; Plan adds
Tasks, Scenario case bindings, Tests and their relationships. Use guarded edits
to keep linked definitions consistent. Validate the model before handing off a
stage. Snapshots include the TaskGraph and referenced test plan. Implementation preflight
also checks planned Test references and required context for declared v2 product
Tasks. Delivery tasks retain their TaskGraph identity and need no invented
product alias. The seed alone is insufficient for a plan with executable tests.

For an older workstream without a model, prepare
`work/<work-id>/engineering-model.json` from
`_band/templates/engineering-model.json`, replace its `work_id`, and populate it
from the existing intent, specification, TaskGraph and test plan. Validate with
`./band model validate --work-id <work-id>`, then run
`./band check-workstream <work-id>` before resuming implementation. Missing models
block named workflow actions. Browsing neither creates nor migrates a model.

The validator dispatches by exact schema. Existing v1 definitions retain their
required intent/parent, field, lifecycle and reference rules. V2 definitions may
omit intent and containment, add `contributes_to` and `enables` support edges,
and attach a Task's qualified `execution` identity separately from its product
identity. Active Scenarios select a canonical plan case by source work, canonical
plan digest and case ID; `covers` must select that same case or use a reviewed
mapping recorded in the plan. A shared criterion alone does not establish flow
coverage. Execution aliases remain distinct from product IDs, delivery state,
verification and declared lifecycle state.

## Document operations

Run `./band model --help` and each subcommand's `--help` for arguments.

- `validate` captures the model and reference closure, checks all rules, then
  rechecks freshness. It writes no model or publication. `--full` currently
  performs the same full check; no incremental validation cache is implemented.
- `admit` validates working inputs before publishing an immutable generation.
  It can recover an interrupted managed edit. Read admission grants no workflow
  or acceptance authority.
- `show` reads admitted bytes. Invalid working definitions produce diagnostics
  and, when available, an explicitly last-validated noneditable generation.
- `edit` requires the complete displayed digest with `--expected` and a JSON
  batch. It stages, validates and publishes coordinated changes together.
- `watch` observes external saves with the optional native `watchfiles` backend.
  `--once` needs only the core dependencies. Full read/action-entry validation
  remains the fallback for missed events.
- `context` resolves an explicit qualified subject or a confirmed recorded
  association for read-only initial-stage intake. It labels later cards and
  tracker references as proposals/external context; supplied tracker data stays
  unverified without an authoritative read, and neither creates execution ownership.

## Initial-stage intake

For an existing modeled subject, Explore and Grill call `./band stage-intake`
against its owning workstream before selecting or creating execution work,
recording intent, or admitting delivery. A proposed execution work ID need not
have a model yet; use the existing subject's work ID for intake.

For the new-feature bootstrap (no existing modeled subject), first apply the
request route and clean-tree checks, then run `./band start-work <work-id>` to
create the branch and seed model. Run `./band stage-intake` against that seed
before recording intent or admitting delivery. Scaffolding grants no intent or
implementation approval. If a named existing workstream is missing its model,
use the older-workstream recovery above instead of treating it as new work.
An intake error is a tooling blocker when documented recovery cannot resolve it;
follow the client tooling boundary in `.agents/band/session.md`.

The stage adapter and `./band model context` use the same resolver and write no
state. When a human confirms an association, the guarded semantic
`associate_subject` action records
the qualified subject, bounded contribution/exclusions, optional execution
owner and attributable history against the captured snapshot. Before presenting
the complete intent for approval, carry that bound subject, source revision,
contribution, exclusions and execution owner into `work/<work-id>/intent.md`.
Required
contribution roles must resolve uniquely from that subject's captured context;
unspecified optional context does not block standalone proposals.

Batch shape:

```json
{
  "commands": [{
    "op": "resolve_decision",
    "id": "a-decision",
    "option_id": "an-option",
    "actor": "Developer",
    "rationale": "Reason for this choice"
  }],
  "files": {"specs/current/example.md": "# Coordinated specification\n"}
}
```

The selected workstream's spec JSON/Markdown and test plan may be staged in
`files`; Engineering Model mutations use semantic commands. Add nodes and their
required edges in one batch. IDs/types are immutable; retired definitions are
terminal. Decisions resolve/reopen/retire through attributable operations, with
prior choices/options retained in history. Other declared lifecycle transitions
may use the type's allowed states; dependency edits reopen affected resolved
decisions transitively. Only resolved decisions, confirmed assumptions and done
tasks satisfy their respective prerequisites.

## Intent preparation

Use this sequence after `./band start-work <work-id>` and initial-stage intake.
Save the following batch as a JSON file outside the worktree (for example,
`/tmp/intent-batch.json`), replacing the example titles and descriptions with the
requested feature. It works against the v2 seed without reading kit source:

```json
{
  "commands": [
    {"op": "revise_node", "id": "purpose", "changes": {
      "title": "Add two numbers",
      "description": "Provide add(a, b) and a standard-library unit test. Intent approval is pending."
    }},
    {"op": "add_node", "node": {
      "id": "scope-choice", "type": "decision", "title": "Addition behavior",
      "lifecycle": "open", "options": [
        {"id": "python-plus", "label": "Use Python addition directly"},
        {"id": "validated", "label": "Add explicit input validation"}
      ]
    }},
    {"op": "add_node", "node": {
      "id": "numeric-inputs", "type": "assumption", "title": "Callers supply numbers",
      "lifecycle": "unverified"
    }}
  ]
}
```

Run `./band model validate --work-id <work-id>`, read `snapshot.digest` from its
JSON output, then run:

```sh
./band model edit --work-id <work-id> --expected <full-snapshot-digest> --batch /tmp/intent-batch.json
```

Read the updated model with `./band model show --work-id <work-id>`. Each batch
changes the digest; validate again before another edit. An invalid batch or stale
digest refuses the edit and leaves the model unchanged. Keep pending decisions
open and assumptions unverified until their evidence or submitted human choice
supports changing them. These model states do not replace intent confirmation.

Supported batch operations:

| `op` | Fields besides `op` |
| --- | --- |
| `add_node` | `node`: complete node definition; use the seed and examples for its shape. New decisions start `open` with at least two `{id, label}` options. |
| `revise_node` | `id`, `changes`: any of `title`, `description`, `reference`, `lifecycle`, `options`; optional `actor`, `rationale`. IDs and types are immutable. |
| `add_edge`, `remove_edge` | `edge`: exactly `{type, source, target}`. |
| `resolve_decision` | `id`, `option_id`, `actor`, `rationale`. The option must belong to an open decision. |
| `reopen_decision`, `retire_decision` | `id`, `actor`, `rationale`. Reopening requires a resolved decision; retirement is terminal. |
| `associate_subject` | `subject`: `{work_id, node_id}`, `revision`: `"snapshot"`, `snapshot_digest`, `subject_snapshot_digest`, `contribution`, `exclusions`, `execution_owner`, `actor`, `rationale`. |

`actor` and `rationale` must be nonempty when required. Change a decision's
lifecycle through its decision operations. For an assumption, use `revise_node`
with `changes: {"lifecycle": "confirmed"}` or `"rejected"`, retaining its evidence
in the work record. A subject association binds `snapshot_digest` to the edited
model and `subject_snapshot_digest` to the subject owner's captured digest;
`execution_owner` is either `null` or an existing qualified Task execution alias.
Supply every association field, using an empty list for no exclusions.

## Replace an unstarted v2 plan

Admit the validated predecessor with `./band model admit`. Use
`./band model edit --replace-plan` with that snapshot digest and
one batch containing the replacement canonical spec JSON and Markdown, test
plan JSON, and TaskGraph YAML. The semantic commands retire superseded local
requirements, Scenarios, Tests, and Tasks and add the new live definitions.
Provide distinct product IDs where the definitions change. The editor checks the
accepted predecessor and exact retained unstarted state, preserves the old
contract in `work/<id>/plan-history/<plan-digest>/`, and validates both the old
case bindings and the new live bindings. Retired definitions retain their
original case and reference fields. A stale or invalid batch leaves the working
documents and admitted generation intact.

Commit the validated documents and continue through the reviewed coordinator
operation in [Spec-to-test completion](spec-test-traceability.md#replace-an-unstarted-plan).
Document staging alone leaves the predecessor execution authority in effect.

## Cooperating workflow actions

`./band model admit --work-id <id> --action <label> -- <program> <args...>`
checks documents before invoking the argv directly (no shell), checks afterward,
and returns a failure if the document state is invalid/stale. The label is
attribution, not permission. Existing worktree/coordinator/approval rules still
apply. Use guarded `edit` for canonical changes inside such an action; raw
definition writes cannot be made equivalent by a later read admission.

Verify, review/completion recording, acceptance checks and inner-loop entry
points require shared model admission for every named workstream. Presence
markers include the working model, tracked HEAD model and published pointer, so
deleting the working file does not bypass admission.

### Explicit v1 migration and representative evidence

Opening or validating a v1 model never converts it. `./band model migrate`
requires the current admitted snapshot digest, a proposed v2 JSON document, and
an `band-engineering-migration-review/v1` approval bound to the canonical source,
target, and preservation-diff digests. Removed IDs, changed historical node
fields, references, or stale review digests refuse. The target passes the same
pre/action/post/publication journal and generation-pointer guard as other model
actions. If a Task is selected, its unique spec and plan passages are resolved
from the exact proposed target snapshot before the migration action runs; the
current v1 snapshot still receives the ordinary pre-check.

`band-workbench-comprehension/v1` records bind ten attributable human answers to
the candidate, snapshot, selected Task/Scenario/Test and inspected dependency
digests. Validation preserves failed assessments and marks changed bindings
stale. It does not generate answers or certify the human. A resolved passage
gate reports that genuine retained execution authority and an independent
human exercise remain prerequisites; passage availability alone never marks a
demo complete.

## Publication and failure boundaries

The publication unit is a complete captured generation selected by one atomic
pointer. Readers use its stored bytes, not partially materialized working files.
A durable journal recovers interrupted edits without replaying the semantic
action; conflicting external saves are refused and preserved.

This is a local cooperating POSIX pilot. File locks and hashed publication
history provide serialization and provenance, not authentication. Raw editors
do not honor those locks; their working files remain untrusted until validation.
Several filesystem replacements are not one distributed transaction. An
invalid external save requires explicit correction/import outside ordinary
blocked actions; the UI does not repair domain documents.

Core validation/editing uses Python standard-library JSON, hash indexes and
iterative graph traversal. Optional UI/watcher dependencies are separate. The
full-guard benchmark below measures actual staged actions; it does not select a
technology or establish a performance target.

## Interactive workbench

Install the optional runtime dependencies and launch the local UI:

```sh
python -m pip install -r _band/ui/requirements.txt
./band ui
```

Set `BAND_MODEL_ROOT` to a repository root when inspecting a different checkout.
The default is this repository. The workbench displays admitted snapshots;
decision forms use the shared expected-digest mutation path and stay bound to
the snapshot shown until the user refreshes. Invalid working state is read-only
and may show the last validated generation. No automatic execution or repair is
performed.

The browser integration test additionally needs the pinned Playwright test
dependency and its Chromium browser:

```sh
python -m pip install -r _band/ui/requirements.txt -r _band/ui/requirements-test.txt
python -m playwright install chromium
PYTHONPATH=_band/scripts:_band/tests python -m unittest test_engineering_ui test_engineering_ui_browser
```

## Validator performance measurement

The reproducible full-guard benchmark runs on disposable copies and emits JSON
to stdout; it does not write repository runtime state:

```sh
PYTHONPATH=_band/scripts python -m engineering_model.benchmark --guard --repeats 15
```

It measures actual pre/action/post/publication paths, rejected pre- and
post-validation paths, component timings and process peak RSS across the pilot
closure and synthetic closures. Results include source hashes and environment;
timings include instrumentation overhead and do not imply cold OS caches or a
performance target. The optional benchmark is evidence for deciding whether a
different implementation technology is warranted, not a claim that Python is
optimal.
