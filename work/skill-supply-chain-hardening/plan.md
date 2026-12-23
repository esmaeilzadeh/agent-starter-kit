# Plan: Karband skill supply chain hardening

## Specification

`specs/current/skill-supply-chain-hardening.json` and its display Markdown are one current specification, revision 1.

## Approach

Ship the reviewed trees and attached notices in the authenticated release and verify their complete inventory through one reader. Publish managed native routing instructions after checking migration ownership and keep external bodies out of discovery roots. Route direct stage reads through the same verifier. Preserve tracker installer pins separately. Add deliberate import and helper commands using private approval state and verified snapshots. Build against the existing release authenticity check and supported client profiles.

Use Bubblewrap on Linux for managed inspection and helper execution. A harmless network-namespace probe passed on the source host. Expose only reviewed read-only inputs, a private scratch output, the required runtime files and a minimized environment. Fail closed when supported isolation cannot be started. Source acquisition is separate and requires approval before contact.

## Work breakdown

| Task ID | Outcome | Depends on | Owned paths | Test IDs | Completion evidence |
| --- | --- | --- | --- | --- | --- |
| SSC-01 | Authenticate offline release bundles | none | See matching TaskGraph paths | SSC-T01, SSC-T03 | Candidate passes mapped tests and independent review |
| SSC-02 | Publish verified client routes and retire legacy skill views | SSC-01 | See matching TaskGraph paths | SSC-T02, SSC-T04, SSC-T05, SSC-T06, SSC-T07 | Candidate passes mapped tests and independent review |
| SSC-03 | Admit explicit extras and isolate managed helpers | SSC-02 | See matching TaskGraph paths | SSC-T08, SSC-T09, SSC-T10, SSC-T11, SSC-T12 | Candidate passes mapped tests and independent review |

## Integration boundaries and test details

- SSC-01 publishes the inventory and verified-byte reader before changing the client entry points. SSC-T01 checks that seam directly. SSC-02 owns client preparation and the offline installed journey in SSC-T02.
- SSC-02 wires the public launcher to the extra-skill dispatcher delivered by SSC-03. It reports an unavailable diagnostic before that module exists. SSC-T04 exercises this routing seam without starting a helper, then checks the built-in stage and client read paths against the shared reader. Later SSC-T10 and SSC-T12 exercise the public dispatcher and its argument propagation.
- SSC-T03 checks inventory rejection and that consumption returns the already validated bytes. SSC-T04 changes a harmless skill file after validation but before routing returns it. It asserts that consumption uses the validated snapshot or refuses cleanly. SSC-T12 uses an equivalent harmless helper mutation and asserts that the replacement is never launched.
- SSC-T11 puts a harmless execution marker in the fetched snapshot. Offline inspection should report its bytes without creating the marker. Run the separate approved helper probe under real isolation and observe that it cannot read a synthetic secret or outside path or connect to a local listener.
- The README release note was delivered in the approved specification-change commit `870d6c29`. Validate that it survives during final review.

## Verification

Execute immutable Red and Green revisions with the instrumented unittest runner, then run independent candidate review, resolve findings and run Karband verification against the final source SHA. Fresh and upgraded fixtures use temporary homes and projects, synthetic credentials, harmless helper programs and no external contacts after acquisition. Validate release manifest inclusion and the README note. Remove fixtures at the end.

When fixture failures expose an unsupported client boundary or lack of sandbox capability, diagnose and preserve the accepted behavior. Use Spec Change if a requirement would need to change. The checkout-trust workstream retains separate ownership and historical approval.
