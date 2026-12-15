# Intent: Fresh subagent context and recoverable work state

## What

Give AskIt coordinators and delegated agents a shared, runtime-independent
contract for bounded context, clarification, and recoverable working state.

- Start each new subagent assignment without inheriting coordinator conversation
  history. Supply its task, scope, work ID, and references to the existing
  artifacts and source it needs. Keep mandatory runtime/project instructions.
- Use existing stage artifacts as authority; do not introduce a separate handoff
  document. Record relevant chat decisions in their appropriate artifact before
  the child acts on them, preserving that artifact's approval requirements.
- Use existing native delegation mechanisms for clarification. A child returns
  a missing-information request with an incomplete/waiting status. The
  coordinator resolves it, asks the human when necessary, records the answer,
  and resumes the same assignment with the updated artifact reference. Native
  live messaging is optional; return-and-resume is the portable baseline.
- Keep one coordinator checkpoint per workstream at
  `work/<work-id>/checkpoints/coordinator.md` and one per logical child
  assignment at `work/<work-id>/checkpoints/<assignment-id>.md`.
- Update checkpoints at dispatch, missing-information requests, answer/resume,
  workflow transitions, interruption when possible, and completion. While work
  is active, update at a cooperative interval controlled by
  `ASK_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS`, default `60` seconds. The setting
  applies to coordinator and children; require a positive integer when set.
- Record task/scope, status, timestamps, authority/artifact references, progress,
  changed files and commits, verification evidence, pending questions, decisions
  with concise rationale, uncertainties, and exact next actions. The coordinator
  also records the current stage, approvals, assignments, child identities when
  available, and child checkpoint paths. Use operational summaries and useful
  working notes, not hidden chain-of-thought or credentials.
- Preserve the last complete checkpoint if a write is interrupted. On recovery,
  read the coordinator and relevant child checkpoints and their authority
  references, inspect repository/runner state, and resume only the recorded
  assignment and authorization. A replacement child must be able to recover
  without the old native session or coordinator chat history.

Apply the shared contract to Cursor, OpenCode, Claude Code, and Codex through
existing coordinator instructions and generated bindings. Add only the small
runtime notes needed to select fresh delegation instead of history forks.

## Why

Reduce repeated and irrelevant conversation context and make decisions
traceable. Preserve enough explicit work state to recover after exhausted
budgets, process failures, or interrupted sessions without reconstructing the
entire conversation. These are reliability and token-efficiency goals, not a
promise of zero hallucinations or measured token savings.

## Non-goals

- New messaging service, orchestration framework, or duplicate handoff format.
- Exporting private internal reasoning, storing credentials, or recording whole
  conversations in the repository.
- Exact wall-clock background checkpointing while an agent is blocked in a tool
  or runtime call; no new watchdog process.
- Restarting without available budget, bypassing approval or clean-tree gates,
  or replaying writes without inspecting actual state.
- Replacing existing TaskGraph, runner checkpoints, verification evidence, or
  human acceptance with an agent's narrative checkpoint.
- Restricting relevant source inspection, changing model defaults, or publishing
  this work to develop/main without the normal workflow.

## Known assumptions

- Intended users are AskIt coordinators and stage/task subagents; the essential
  jobs are starting bounded work, clarifying missing context, saving progress,
  and recovering the same authorized assignment.
- Existing artifacts can hold required chat decisions. If a decision changes
  approved scope or requirements, obtain the existing required approval first.
- Stable logical assignment IDs keep concurrent children from overwriting one
  another's checkpoints. Each actor owns its own checkpoint.
- Fresh means no inherited coordinator transcript; system/project instructions,
  selected artifact contents, and the child's own same-assignment history may
  still be present. New independent assignments do not resume unrelated children.
- The interval is cooperative. A long tool call can delay a write; recovery uses
  the latest successfully saved checkpoint and requires available budget.
- Checkpoints are recovery notes, not proof of completion or new execution
  authority. Preserve human changes and existing one-writer/clean-tree rules.
- Keep this an instruction/template change with focused generation/contract
  checks; reuse existing writing and delegation mechanisms.

## Open questions

No unresolved product questions after the conversation's scope clarifications.
The required model-plan and complete-intent confirmations remain pending.

Implementation must inspect the active native spawn schema rather than assume
that every Codex client uses the same parameter name. Real runtime tests remain
limited by installed clients and available authenticated sessions.

<!-- Separate missing facts from unresolved goals, tradeoffs, and preferences.
Investigate facts; obtain human decisions for load-bearing product choices. -->

## Human decisions

- The user requested selected documents instead of inherited chat, and required
  relevant chat decisions to be recorded in the repository.
- After discussing runtime differences, the user requested starting with the
  shared policy rather than new runtime infrastructure.
- The user requested child checkpoints at each communication step and an
  environment-controlled interval defaulting to one minute, then extended the
  same requirement to each workstream's coordinator.
- On 2026-12-15 the user said `ok go with it` after the scope and pending trust
  gate were explained. This authorizes preparation and checkout trust, but is
  not recorded as approval of an as-yet-unpresented complete intent/model plan.
- No extra Community Skill is proposed: the local catalog revealed none that
  changes this feature's What/Why. Existing required methods remain in effect.

<!-- Record approved choices and assumptions. Intent approval authorizes supported
elaboration; unresolved product behavior choices return to the human. -->

## E2E

Applicability: `applies`

Journeys and outcomes: a coordinator starts a fresh child using existing
artifact references; the child requests missing information and remains
incomplete; the coordinator records the answer and resumes the assignment;
both actors update their checkpoints at transitions and after the configured
interval; a replacement actor recovers the authorized next step from saved
state; completion writes a terminal checkpoint. Verify generated bindings
reference the shared contract for all four runtimes.

Environment: disposable source/client fixtures and repository generation tests,
with a simulated interrupted assignment and synthetic artifacts. Exercise the
default 60-second setting, a short override, invalid input handling, and an
interrupted checkpoint replacement. Native smoke tests are limited to clients
with an available authenticated delegation interface; never claim absent live
coverage. Reset: delete only disposable fixtures. Checkpoints must not authorize
scope changes, duplicate unfinished writes, or bypass existing state gates.
