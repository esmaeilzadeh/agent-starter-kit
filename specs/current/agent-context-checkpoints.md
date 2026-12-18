# Specification: Fresh delegation, checkpoints, and saved model decisions

## Status

CURRENT — derived from the approved intent; independent Challenge is required before implementation.

## Goal

Use bounded artifact-based delegation and recoverable operational state while
reusing human-confirmed model choices. Authority is the approved
`work/agent-context-checkpoints/intent.md` and its recorded approval.

## Behavior

### Delegation and clarification

The shared delegation policy is the single contract. Session/task entrypoints and
all four generated runtime agent formats point to it. A new assignment starts
fresh; the coordinator supplies its work/task identity, scope and artifact paths.
Runtime-required instructions and relevant source inspection remain available.
A child missing information checkpoints a waiting state and returns a question.
The coordinator records the resolved answer in the existing authoritative artifact
(using its approval rules), checkpoints its action, and resumes that assignment.
Native live messaging may use this same contract. Do not copy coordinator chat.

### Operational checkpoints

Use `work/<work-id>/checkpoints/coordinator.md` and
`work/<work-id>/checkpoints/<assignment-id>.md`, one owner per file. Supply one
small shared CLI/file utility through the existing Karband dispatcher for atomic
save, read and cooperative due checks; it is not a scheduler or new runtime.
The interval is `ASK_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS`, positive integer,
default 60. Save immediately on workflow/communication transitions and completion;
check elapsed time at available execution boundaries during active work. A long
native call may delay the next save. No background watchdog is required.

A checkpoint has a timestamp, logical work/actor identity, operational status and
a readable summary of scope, authority references, progress, changed files and
commits, verification evidence, pending questions, decisions with short rationale,
uncertainties and next actions. Coordinator notes include stage, approvals and
child assignment/native IDs and checkpoint paths when available. Narrative
content is supplied by the actor; it excludes credentials and private internal
chain-of-thought. A regular Markdown file remains inspectable without the CLI.

Use a same-directory temporary file and atomic replacement, preserving the old
checkpoint on error. Validate identifiers and path components; refuse symlinks,
nonregular or executable targets and directory/path traversal. Read errors and
invalid settings fail visibly. Different logical actors have different paths.

On recovery, read the relevant checkpoints and authority references, inspect
actual Git and runner state, then continue only the recorded authorized work.
No automatic native-session resurrection, budget extension, replay, or approval
is implied. Preserve existing TaskGraph and clean-tree rules. Commit operational
notes at meaningful boundaries with the rest of the work; interval writes are
not a separate Git commit requirement. Verification may treat only regular
nonexecutable checkpoint Markdown as output, following its existing output-file
pattern; real source changes, symlinks and executable files still invalidate it.

### Model decisions

Reuse the existing model resolver and project configuration. A human can submit
and store a project-scoped plan once; later new workstreams inherit it without a
new model question. Keep plans separate by active runtime and preserve existing
workstream decisions, overrides and legacy exact choices. Existing repositories
with no submitted project record remain unconfirmed. Merely installing Karband or
having stage defaults is not consent. Submission errors do not silently approve
or replace another repository/runtime's plan. Capability gaps or a requested
model change reopen only the missing decision.

For unconfirmed Codex clients, propose the human-selected Sol/Luna high stage
matrix in the approved intent. Exact implementation policy is the proposal;
client changes remain possible at its one-time review. Source proposals contain
no client consent. Other runtimes use their own verified native choices rather
than copying incompatible vendor identifiers. Save the new client's submitted
choice in its own project configuration; do not copy this source repo's consent.
Challenge defaults to Sol high. The coordinator may select Astra medium for a
materially worthwhile independent challenge, recording why and what actually ran
in the challenge artifact. That exception does not replace the saved default.

## Interfaces

Use the existing `karband` dispatcher and `./band` for candidate-source tests.
A small agent-checkpoint operation saves supplied Markdown summaries, reads them,
and answers whether the cooperative interval is due. Document the concrete CLI
in help and shared policy. Extend the existing model-decision save/show/resolve
interfaces for explicit project submission and inheritance; preserve current
workstream-only calls. Native tools continue to own spawn, messages and resume.

## Acceptance criteria

### AGC-01

Given a coordinator or generated stage agent starts a delegated assignment, when it loads the shared delegation contract:

- The contract requires fresh child context, task and existing artifact references, and a waiting clarification result followed by recorded answer and same-assignment resume.
- Every supported runtime projection reaches the shared contract; mandatory runtime instructions and relevant source access remain available.

### AGC-02

Given a coordinator or logical child assignment has an operational checkpoint, when its checkpoint is saved and its next cooperative update is checked:

- The default interval is 60 seconds and a positive integer environment override is honored.
- Invalid intervals fail visibly without replacing a valid checkpoint.
- Transition saves are immediate, and running, waiting, interrupted and complete states are representable.

### AGC-03

Given a previous valid checkpoint or an unsafe work/assignment path exists, when a save is interrupted or targets a symlink, executable or escaping path:

- The previous complete checkpoint remains readable on failed replacement.
- Unsafe targets are rejected without changing outside files.
- Separate assignments and the coordinator cannot overwrite each other through path aliases.

### AGC-04

Given coordinator and child summaries name authoritative artifacts, pending requests and next actions, when a fresh process reads the saved checkpoints after interruption:

- It obtains the saved summaries, status and artifact references without the old native conversation.
- Recovery instructions require checking real repository and runner state and available budget, preserving existing approval and one-writer gates.
- Notes contain concise operational summaries rather than hidden chain-of-thought or credentials.

### AGC-05

Given a client has explicitly submitted a project model decision, when a new workstream requests its effective plan:

- The submitted models, efforts and implementation policy are reused without a model-plan question.
- An unrelated repository or runtime remains unconfirmed and existing workstream decisions or legacy exact overrides remain intact.
- Malformed or unavailable model choices do not create or silently replace consent.

### AGC-06

Given a new codex client has no submitted model plan, when karband presents its proposed stage plan and records a submitted choice:

- The proposal uses Sol high for 01, 02, 03, 05, 07 and 10 and Luna high for 00, 04, 06, 08 and 09.
- The implementation policy is exact for this submitted plan.
- Ordinary Challenge uses Sol high; a warranted Astra-medium challenge records a reason without changing the saved default.
- Other runtimes retain native identifiers and require their own availability and consent decisions.

### AGC-07

Given checkpoint notes change after a verified candidate or ordinary source/human edits exist, when cleanliness and verification reuse are evaluated:

- Operational notes never become execution, approval or verification authority and do not conceal other source edits.
- Regular nonexecutable checkpoint Markdown can be excluded from verification-result input identity as operational output.
- Executable or symlinked checkpoint files and changes to real source still invalidate reuse; the clean-tree policy continues to require committed or reconciled source changes.

## Constraints and source intent

All behavior above derives from approved intent What and Known assumptions:
existing artifacts and communication, cooperative one-minute updates, recovery
notes for coordinator/children, durable one-time model decisions, and no new
messaging or orchestration framework. Atomic writes/path checks are necessary
to preserve the requested last-complete checkpoint. Output identity handling
keeps the existing verification receipt useful across operational-note updates;
it does not weaken source/approval gates. No raw internal reasoning is stored.

## Non-goals

No hard real-time heartbeat, messaging daemon, universal native-tool interception,
automatic budget extension, hidden reasoning export, or replacement of runner
state, human approvals and final acceptance. No model consent inferred from
installation, source defaults, or another repository's record.

## Open questions

None. Native smoke coverage is limited to authenticated available clients; tests
of emitted instructions do not prove every runtime/model obeys them.

## E2E

Applicability: `applies`. Use disposable repositories and synthetic summaries,
authority artifacts and model choices. Save coordinator and child state, request
clarification, record an answer, resume by reading through a new process, and
finish both actor files. Exercise default/override/invalid intervals and failed
replacement. Submit a client plan once, query a new workstream, and verify a
separate repo/runtime remains unconfirmed. Generate all runtime bindings and
check shared-contract reachability. Preserve ordinary source dirtiness and
verification guards. Reset by removing only disposable fixtures. Record any
missing native live coverage explicitly.
