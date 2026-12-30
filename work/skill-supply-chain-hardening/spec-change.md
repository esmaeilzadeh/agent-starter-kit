# Specification change: distribute reviewed skill bundles with Karband

## Current specification

- `specs/current/refactor-inner-loop.md` preserves upstream pins and forbids vendoring upstream skill trees. It requires the managed TDD override in both installed views.
- `specs/current/humanizer-human-docs-only.md` forbids vendoring Humanizer and Writing for Agents and describes preparation through the skills CLI lock record.
- `specs/current/client-security-hardening.{md,json}`, criterion CSH-005, requires verified release selection, source pins, exact package installer pins, source approval before fetch and propagation of required preparation failures.

## Proposed change

Allow reviewed, license-compatible skill trees in the authenticated Karband release. Keep upstream source and commit identities, notices and complete file inventories. Replace skills CLI lock records as the authority for those bundled files. Keep exact package pins for package installers that remain in use.

Retain the TDD override, skill routing and editorial constraints, optional/required semantics, explicit approval before new source contact, and required preparation failure behavior. The new criterion registry adds offline preparation, installed integrity, reviewed activation, revocation, managed helper isolation and the OpenSpec boundary.

## Why

The approved intent requires offline preparation of the reviewed skills. The current no-vendoring rules prevent that outcome. The skills.sh directory incident also showed that listing identity and scanner badges cannot substitute for content review.

## Alternatives

- Approve the limited amendment and ship reviewed bundles. Karband owns the imported inventory and must review upstream updates before shipping them.
- Keep the current specifications. Continue to use the reviewed pinned sources and package installer. Offline preparation of bundled skills remains blocked by the no-vendoring constraints.

## Impact and transition

Preserve historical approvals and evidence. Update the current clauses and their canonical metadata if the decision is approved. Maintain ordinary preparation entry points and preserve unrelated user files during migration. Add a note beside README installation instructions directing users to the latest stable Karband release for security fixes, while explaining that a pinned command should be updated to the release they reviewed.

The separate checkout trust workstream retains its existing scope and decision. This change does not alter release verification or OpenSpec integration.

## Decision

Approved by the user through the runtime choice control on 2026-12-23: **Approve spec change**. The choice was presented against proposal commit `ba978a5b`. It authorizes the limited contract amendment above. The user separately requested the README note. The approved intent and assumptions remain unchanged.
