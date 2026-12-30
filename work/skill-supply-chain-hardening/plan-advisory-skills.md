# Plan: user-managed community skills

## Specification

`specs/proposals/advisory-community-skills.{md,json}`, revision 2, reviewed at `ab6e29a6`. The user approved the revised intent and Spec Change. This plan correction stops before the implementation loop.

## Work breakdown

| Task ID | Outcome | Depends on | Owned paths | Test IDs | Completion evidence |
| --- | --- | --- | --- | --- | --- |
| ACS-01 | Remove acquisition and preserve Jira pins | none | Matching paths in advisory-plan/tasks.yaml | ACS-T01, ACS-T02, ACS-T03, ACS-T04, ACS-T05 | Mapped assertions pass and candidate receives independent review |
| ACS-02 | Make stage guidance advisory and independent of community skills | ACS-01 | Matching paths in advisory-plan/tasks.yaml | ACS-T06, ACS-T07, ACS-T08, ACS-T09 | Mapped assertions pass and candidate receives independent review |
| ACS-03 | Align current contracts and operator guidance | ACS-02 | Matching paths in advisory-plan/tasks.yaml | ACS-T10 | Mapped assertions pass and candidate receives independent review |

## Acquisition and Jira boundary

ACS-01 changes the public and internal acquisition callers together. Cover `prepare`, `prepare-skills`, install, upgrade, `upgrade --prepare`, sync, session, retained flags and direct preparation APIs. Ordinary stages never query community registries or fetch content. Legacy preparation returns explicit independent-install guidance. Recommendations cannot mutate settings.

Jira imports `distribution.read_pins()` from `tracker-mcp.py`. That validator currently requires both community skills and the skills CLI metadata as well as the tracker pin. Preserve that import and the existing reviewed dependency-pin record during this change. Remove or disable acquisition code without deleting or loosening the shared validator. Any later metadata simplification must separate tracker validation before deleting its input fields. ACS-T04 exercises the actual tracker launcher using dummy credentials and a fake safe uvx, asserts exact wheel URL and SHA-256 and environment, and checks corrupt-pin refusal. ACS-T05 covers the client setup/release journey.

## Stage and adapter boundary

ACS-02 owns canonical stages, session guidance, editorial rules, local task-loop pointers, the Build Spec's repeated skill-before-grill instructions and generated client surfaces. Replace mandatory use of community skills with native contracts. Check all stage paths, including 02 through 04, and generated stock rules. ACS-T06 checks effective recommendation instructions and an acknowledgment fixture. Semantic review must inspect those instructions because deterministic tests cannot prove future model behavior. Keep the independent native client's global discovery limit explicit.

## Contract reconciliation

Before accepting a replacement execution contract, promote the ACS specification through the guarded document workflow and preserve prior specification versions in Git. Reconcile the current SSH bundle requirements, `pin-skills-v1.2.3`, `humanizer-human-docs-only`, RF-006 and CSH-005 requirements which require acquisition or TDD patching. Preserve CSH release and Jira protections. Reconcile affected production verification checks under the task that owns each changed behavior. ACS-03 finishes help, completion, contract displays and operator documentation. It does not invent a separate installer or security service.

## Test and verification contract

`advisory-plan/test-plan.json` gives canonical case IDs, Given/When/Then, assertion obligations, runner arguments, source files and exact task scopes. `advisory-plan/tasks.yaml` gives task dependencies and disjoint ownership. Do not equate failed network access with absence of attempts: instrument and assert the attempted calls themselves.

Use fresh and upgraded disposable repositories and test homes, a harmless user-installed skill, project-authored adapters, fake acquisition tools and synthetic Jira credentials. Do not contact live trackers. Exercise required, optional and malformed manifest entries. Compare user files and discovery settings before and after acknowledgment and sync. Clean up fixtures. Runtime tests belong to later implementation and verification.

## Admission status and stop

These are reviewed replacement planning artifacts, not implementation authorization. The current model's Scenario `case` fields are pinned to the earlier plan digest. The guarded editor's mutable fields exclude `case`, and the documented migration supports only v1-to-v2. Rebinding the existing v2 model therefore needs a supported tooling repair or an explicitly authorized workstream transfer. Keep the old TaskGraph and accepted-tests authority intact until that is resolved. Never start the obsolete SSC tasks.

After model rebinding is supported, retire the old SSH/SSC model nodes while retaining historical identity, publish the ACS spec/model/task/test contract together, independently review exact digests, and record the accepted-tests ref through the coordinator. Reconcile the retained pending coordinator checkpoint to the new graph before selecting any task. Preserve approved intent bytes. The user explicitly requested stopping before the implementation loop.
