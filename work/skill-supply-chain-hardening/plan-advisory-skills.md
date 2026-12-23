# Draft plan: user-managed community skills

## Specification

`specs/proposals/advisory-community-skills.{md,json}`, revision 2. Promote after reconciling the current contracts in the approved Spec Change.

## Tasks

1. Replace community acquisition in the public prepare, install, upgrade and sync paths. Preserve compatibility diagnostics and owned user files. Exercise the legacy flags in disposable clients and instrument attempted network and installer calls.
2. Replace automatic community skill use and discovery in stages 00 and 01 and editorial stages with native Karband guidance. Present relevant recommendations with source, known or unknown revision, and the user responsibility caution. Synchronize generated adapters without changing user-owned content.
3. Reconcile current specifications, user documentation, help and existing verification contracts. Preserve release verification, tracker setup and the latest-release security note. Verify missing community skills, pre-existing user skills, and operation without OpenSpec.

## Test obligations

Map each ACS criterion to integration and end-to-end cases using fresh and upgraded repositories and private test homes. Assert attempted calls, not just denied network access. Compare project settings and user skill bytes before and after suggestions and upgrades. Test optional and required skills, missing source metadata and both known and unknown revisions. Test all compatibility flags and entry points.

## Authority before implementation

The existing TaskGraph and accepted-tests ref describe SSH bundle work and cannot authorize these tasks. Reconcile the current contracts through guarded edits. Build and independently review a new ACS TaskGraph and test plan, record exact candidate-bound approval, and update the accepted-tests authority through the coordinator. Preserve the existing intent approval. Observe the implementation model in the active Codex session before invoking the implementation gate.
