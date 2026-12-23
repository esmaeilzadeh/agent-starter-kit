# Intent: Secure Karband's skill supply chain

## What

- Ship reviewed, license-compatible skill bundles with authenticated Karband releases. Freeze the audited revisions for Matt Pocock's core skills, including Wayfinder, Grilling, TDD and Writing for Agents. Retain reviewed optional bundles and verify the final TDD override along with upstream files. Normal preparation and stage execution must work without skills.sh, upstream Git or the npm skills installer.
- Remove automatic community skill discovery from stages. Keep skills.sh available for deliberate discovery only. Require a trusted upstream source, immutable revision, review of the complete file set and explicit approval before activating an extra or updated skill. Keep content under review outside client discovery paths.
- Verify every managed file and its provenance before publishing it for discovery and at Karband-controlled use. Reject modified, revoked and unexpected files and unsafe links, and report how to restore the approved bundle. Preserve unrelated user files. Distribute revocations through authenticated release updates that can be used offline once installed.
- Restrict network, filesystem and credential access for skill review and any helper execution managed by Karband. Document how to use an isolated client profile and audit global duplicate skills where native clients control discovery.
- Treat OpenSpec as a separate dependency boundary. Karband's specification stages use local contracts and reviewed Writing for Agents. Leave the installed global OpenSpec CLI outside those stages. If a future integration activates it, require independent version and artifact review before admitting it.

## Why

The December 2026 LeaderboardCoup campaign used lookalike listings and upstream revisions that changed after scans. Karband's published pins protected the inspected upstream snapshots, while preparation still ran an npm CLI with a floating dependency and clients could read local files after those files drifted. The release should determine exactly which skill instructions and helpers Karband exposes.

## Non-goals

Host forensics, automatic deletion of global skills, introduction of OpenSpec as a runtime dependency, production publication, and remediation of unrelated upstream projects. Checkout trust removal is governed separately by the already approved `remove-checkout-trust` workstream.

## Known assumptions

- The previous audit and existing exact pins are the starting point. Import and review each complete tree and its license before distribution. Domain Modeling and global copies outside the manifest remain outside the trusted bundle. Restore TDD's reviewed override using the current Karband path.
- Verify through established release and digest tooling. A human reviews any change to upstream origin, revision, license, instructions, or executable helpers before it enters a bundle. Listings, ranks, badges, and approval of a URL alone grant no execution authority.
- Use existing client integration and preparation entry points. A failed check must leave the unexpected skill inactive through Karband and give the operator a repair path. Karband can enforce policy on its own skill views and managed command paths. Native agent runtimes control independent global discovery and tool permissions.
- Offline clients have the revocation information in their last authenticated release. Repository configuration cannot approve arbitrary replacements for reviewed bundled content.
- Use harmless fixture skills and disposable clients for verification. Follow the confirmed Codex model plan and proceed through Verify and human Accept.

## Open questions

No unresolved product preference is required for this approval. License and client capability checks are evidence to gather before marking the spec current. Bring any material deviation from the above behavior back as a decision.

## Human decisions and evidence

- The user directed Karband to use the previous security assessment as intent and follow the workflow through completion. The user separately authorized handling checkout trust and requested removal of that process.
- Audit at source revision `5e5e886f` compared all files for nine installed manifest skills with their pinned upstream trees. The only difference was the known legacy path in the appended TDD override. A separate check matched the 389 published OpenSpec 1.13.0 package files, excluding independently resolved dependencies. The inspected locations showed no match against the campaign indicators checked.
- Sources include the [Vercel bulletin](https://vercel.com/kb/bulletin/security-bulletin-malicious-agent-skills-listed-on-skills-sh) and [JFrog investigation](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/). Popularity and scan results are insufficient approval evidence.

Explore skipped: evidence sufficient for intent.

## E2E

Applicability: `applies`.

Use disposable fresh and upgraded client repositories, clean user profiles and harmless fixtures. With network denied, install the candidate bundle, prepare the skills and exercise the affected stages. Verify exact installed content and ownership, preservation of user files, and clear diagnostics for tampering, unexpected helper files, symlinks and revoked revisions. Exercise intentional addition of a reviewed extra skill, rejection of unreviewed changes, and restoration from a valid bundle. Verify restrictions on managed helpers with dummy credentials and disposable paths, and confirm specification stages run without a global OpenSpec installation. Reset by removing the fixtures.
