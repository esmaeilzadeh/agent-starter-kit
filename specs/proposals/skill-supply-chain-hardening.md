# Karband skill supply chain hardening

Status: PROPOSED
Intent: `work/skill-supply-chain-hardening/intent.md`
Criterion registry: `skill-supply-chain-hardening.json`

## Distribution and use

- **SSH-001 Offline distribution.** Install, upgrade and prepare the selected bundled skills from a verified Karband release without contacting a skill registry, npm or upstream Git. Preserve each upstream source, immutable commit, tree identity, notices, and file inventory. Keep the supported clients and required/optional semantics. For bundled and reviewed extra community skills, publish only Karband-owned routing instructions in native discovery directories. Native stage definitions and independently authored client customizations retain their existing ownership. The reviewed skill bodies and helpers live outside those directories and the router loads them through the verified Karband entry point. TDD's final inventory includes the Karband override pointing to the current task loop. Preserve `SKIP_INSTALL=1` as validation only.
- **SSH-002 Admission and integrity.** Verify the complete managed tree before publication and before every Karband-controlled read or execution admission. Use the verified bytes for the read or execution. Route built-in stages and managed client adapters through that entry point. On upgrade, remove or retire legacy raw managed skill views from discovery only when Karband can establish ownership. If ownership is uncertain, identify the conflict and ask the operator to move the directory or use an isolated client profile. Use the manifest from the authenticated release or, for a reviewed extra, an approval bound to its exact inventory outside checkout control. Require ordinary files and directories. Refuse missing, added, changed, linked or revoked content. Report the affected skill and restoration path. Preserve unrelated files and avoid replacing paths without established ownership or explicit migration approval. A failed admission cannot emit skill instructions, select a stale copy or run a helper.
- **SSH-003 Explicit extras and revocation.** Stages may suggest already approved skills. Discovery of new skills is an explicit operator action. Review an approved canonical upstream source and immutable commit in an isolated location, with the entire file set and provenance visible before activation. Approve source contact and separately approve the reviewed contents. Any content or provenance change requires a fresh content decision. A verified release can revoke a source revision; revocation wins over a local content approval. Report the installed release's revocation scope without requiring online checks.
- **SSH-004 Managed helper isolation.** Treat skill Markdown and helper code as external inputs. Fetch only the approved source and revision into a clean location outside active skill directories. Inspect the quarantined snapshot as data in a credential-free environment with network disabled. Karband-managed helpers run only through an isolation boundary that restricts visible filesystem, network and credentials. If that isolation is unavailable, refuse managed helper execution. Document client profile setup and global skill inspection for the paths outside Karband's control.
- **SSH-005 OpenSpec boundary.** Exercise 02 Spec, 03 Spec Challenge and 04 Spec Change with their local contracts and verified Writing for Agents in a profile with no OpenSpec executable. Treat future activation of OpenSpec as a separate, reviewed dependency.

## Source evidence

The approved intent establishes the trust boundary, lifecycle and offline requirement. Inspected license files at the pinned commits are MIT for Matt Pocock and Humanizer, and Apache 2.0 for the Streamlit repository and Anthropic's Frontend Design directory. Carry the corresponding notices with imported files and verify full tree contents before admission. Keep an operator-visible record of the pinned source, license and imported paths.

Place this note under README’s Install Karband heading.

> Use the [latest stable Karband release](https://github.com/esmaeilzadeh/agent-starter-kit/releases/latest) to receive security fixes. For a reproducible install, pin the exact release you reviewed.

The current no-vendoring clauses in `refactor-inner-loop.md` and `humanizer-human-docs-only.md` require explicit amendment before this specification can become current. CSH-005's immutable release, reviewed provenance, approval before fetch and mandatory failure requirements continue to apply.

## Verification

Use disposable fresh and upgraded clients, synthetic secrets, harmless helper files and an isolated user profile. Disable network for preparation and the managed helper check. Compare installed inventories, exercise tampering and revocation failures, confirm unrelated skill directories survive, and restore from verified files. Exercise deliberate import and verification against a local controlled source fixture. Exercise specification stages without OpenSpec. Discard the disposable clients afterward.
