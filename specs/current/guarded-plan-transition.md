# Guarded replacement of a Karband v2 plan

Status: CURRENT

Source: the approved intent for `guarded-plan-transition`.

The coordinator replaces a reviewed plan in an existing workstream whose tasks are all unstarted. Keep document staging and explicit coordinator authority separate. Retire the superseded definitions and preserve the prior specification, test bindings, accepted authority, and checkpoint history. Validate new live bindings against the canonical plan. Existing workstream identity and intent approval are preserved.

## Acceptance criteria

### PT-001

Given A valid v2 model and a superseding specification and test plan, when The coordinator stages the guarded document transition:

- Replacement active Scenarios and Tests resolve to the new canonical plan.
- Retired nodes retain their original identities and exact historical case and reference bindings.
- The earlier specification and plan remain inspectable by exact identity.

### PT-002

Given A stale snapshot or replacement with invalid live bindings, when The coordinator attempts the guarded document transition:

- The operation refuses the requested change.
- The working documents, admitted generation, and accepted-tests authority retain their prior values.

### PT-003

Given A reviewed replacement graph and an exact retained checkpoint of entirely unstarted tasks, when The coordinator admits the replacement execution plan:

- The current accepted-tests authority and reconciled pending task state identify the replacement.
- The prior accepted contract and checkpoint remain reachable and unchanged.
- Replacement tasks are eligible only after the documents, acceptance, and checkpoint agree.

### PT-004

Given A stale or unreviewed replacement, or a prior graph with a live or previously attempted task, when The coordinator attempts the execution plan transition:

- The command refuses adoption before granting replacement authority.
- The retained prior authority and checkpoint are preserved.

## End-to-end verification

Use disposable local Git repositories with v2 definitions, an accepted plan, and retained checkpoints. Run the public commands for a valid replacement, a stale or malformed replacement, and a transition while a task has started. Compare the resulting source and authority records. Remove the fixtures after use. Apply the verified transition and separately verify the advisory-skills workstream before release.
