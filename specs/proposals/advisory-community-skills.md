# Community skills are user-managed

Status: PROPOSED
Workstream: `skill-supply-chain-hardening`

## Behavior

- **ACS-001** Karband install, upgrade, sync, session, stages, and legacy prepare entry points do not download, install, update, or automatically invoke community skills. Normal stages do not query a community registry or fetch skill contents. A project manifest or accepted recommendation cannot trigger acquisition. Legacy prepare commands explain independent installation. Existing compatibility flags must not restore acquisition.
- **ACS-002** Stages 00 and 01 may suggest a relevant skill, with its reason, canonical upstream source, and known exact revision. Label an unknown revision. Warn that official sources and passing scans may still contain harmful instructions. The user independently reviews and installs it. Acknowledging a suggestion does not change project settings or skill files, or launch an installer.
- **ACS-003** Normal stages operate in a fresh client without community skills. Built-in stage and project-owned adapters remain available. Missing community skills do not trigger preparation or block the workflow.
- **ACS-004** Upgrades and compatibility commands preserve existing user-managed skills and unrelated files. Users control their agent client's discovery of independently installed skills.
- **ACS-005** Preserve release verification, tracker setup, and the README advice to use the latest stable Karband release for security fixes. OpenSpec remains outside Karband's runtime dependencies.

## Migration and authority

This proposal implements the approved `work/skill-supply-chain-hardening/spec-change-advisory-skills.md` and revised intent. It replaces the pending bundle, verified-loader, revocation and sandbox plan in `specs/current/skill-supply-chain-hardening.md`. Reconcile existing specifications and their structured criteria which mandate preparation, source installation, or a managed TDD override. Retain historical decisions and accepted-test authority without attributing obsolete evidence to this revised contract.

## Verification

Use disposable fresh and upgraded clients, network-denied acquisition paths, and a harmless pre-existing user skill. Exercise public install, upgrade, sync, prepare, and stages 00 and 01. Check the caution and source attribution, absence of installer/network invocation and project mutations after recommendation, preserved user files, built-in stages, release verification, and tracker setup. Exercise missing-skill operation and compatibility flags. Delete fixtures after use.
