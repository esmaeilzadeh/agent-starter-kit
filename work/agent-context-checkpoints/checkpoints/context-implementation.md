# AGC-CHECKPOINT implementation checkpoint

Status: running. Task: AGC-CHECKPOINT. Workstream: agent-context-checkpoints.
Updated: 2026-12-15 20:39 UTC (cooperative update).

## Scope and authority

Implement the pinned AGC-CHECKPOINT outcome on `agent/agent-context-checkpoints`.
The accepted spec, seven named cases, and owned paths are pinned by the current
workstream entry. This note records operational state; it grants no approval or
verification authority.

## Current state

- TaskGraph revision 2: AGC-CHECKPOINT running; AGC-MODELS pending.
- Starting source: `78fa728f`.
- Test commit `57db2fe9` has the seven named cases. Its first traceability attempt
  collected the cases but all failed in fixture setup because `.agents/verification`
  does not exist in the source layout; it is retained as a rejected attempt.
- Fixed the fixture to use the copied `.agents/ask/verification` package. Next:
  commit this correction, obtain assertion Red, then implement the smallest Green.
- Relevant shared patterns identified: `inner_loop.checkpoint._atomic_write`,
  `verification.state._files`, and the existing verification-state fixtures.

## Decisions and risks

- Keep checkpoint Markdown actor-supplied; the utility adds identity/status/time.
- Use same-directory atomic replacement and reject unsafe filesystem targets.
- Extend verification identity exclusion only for regular nonexecutable
  `work/<id>/checkpoints/<actor>.md`; leave the source clean gate unchanged.
- The approved delegation-policy edit changes the accepted policy pin. After
  committing Green, stop before Green traceability until the parent obtains
  independent exact-policy review and repins authority.

## Next actions

1. Commit the seven named tests and retain assertion Red against that SHA.
2. Implement CLI, shared policy pointers, runtime templates, and verification
   state support; regenerate projections with `./ask sync`.
3. Run focused and declared checks, then commit the candidate and report its SHA.
4. Stop for independent policy review before Green traceability.
