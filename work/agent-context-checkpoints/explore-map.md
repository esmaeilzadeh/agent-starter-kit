# Explore Map: Fresh context and recoverable agent state

## Destination

Establish whether the supported runtimes can delegate without copying the
coordinator conversation and reuse existing communication/artifact mechanisms.

## Evidence

Source baseline: `8ac8b0666f8b40fa7a2afa36a2f2e313b41bd0d4` (develop).
The shared delegation policy is `_ask/policies/delegation.md`; session/task-loop
instructions and `.agents/ask/bindings/templates/agent*` are the existing entry
points. The templates currently point at stage protocols but do not require
fresh context or operational checkpoints. Existing inner-loop checkpoints and
clean-tree retention remain independent machine-state authority.

Official sources checked on 2026-12-15:

- Cursor: <https://cursor.com/docs/subagents> documents fresh context without
  prior conversation history, explicit delegation prompts, and child resumption.
  The vendor URL currently redirects to its Agents Window documentation.
- OpenCode: <https://opencode.ai/docs/agents/> documents fresh child sessions.
  Installed version is 1.18.31; its native task source creates a new session and
  supplies the explicit prompt unless a task ID resumes an existing session:
  <https://raw.githubusercontent.com/anomalyco/opencode/v1.18.31/packages/opencode/src/tool/task.ts>.
- Claude Code: <https://code.claude.com/docs/en/sub-agents> distinguishes fresh
  ordinary subagents from full-conversation forks. It documents denying
  `Agent(fork)` and turning fork mode off. Ordinary project instructions and
  selected preloaded skills can still be supplied. Claude is not installed here.
- Codex: <https://developers.openai.com/api/docs/guides/responses-multi-agent>
  documents context propagation through `fork_turns`. This session's callable
  spawn schema explicitly supports `fork_turns: "none"`, while other native
  clients may expose a different schema. New threads and forks are distinct:
  <https://learn.chatgpt.com/docs/app-server>.

Installed CLI versions observed: Cursor `2026.09.26-dd393fe`, OpenCode `1.18.31`,
Codex `0.177.4`. No live child-context or interruption smoke test was performed.

## Remaining knowledge gaps

During specification, inspect existing generated-client delivery and runtime
checkpoint retention to keep new operational notes compatible with current
clean-tree and one-writer rules. Do not infer native agent availability from a
CLI's presence. Instructions alone cannot mechanically prevent every invalid
native spawn; do not advertise a new enforcement layer.

## Decisions so far

The human selected a shared policy, existing artifacts and communication,
cooperative default-one-minute checkpoints, and coordinator as well as child
recovery. Private chain-of-thought is excluded; record concise working summaries.

## Out of scope

New runtime, messaging daemon, handoff format, automatic budget extension, and
replacement of existing runner state/evidence.

## Handoff to Intent

All supported runtime families provide a fresh-context path; whole-chat
inheritance is not inherently required. Use existing stage artifacts and
native request/return/resume mechanisms. Record the human's checkpoint scope in
intent, including cooperative timing and validation before recovery. Remaining
implementation facts are native schema differences and compatibility with
existing checkpoint/clean-tree machinery. Required model and complete-intent
choices remain unsubmitted; do not implement production changes yet.
