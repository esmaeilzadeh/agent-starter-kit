# Spec change: recommend community skills without installing them

## Current decision

The current workstream would distribute reviewed community skill bundles, admit extras through a Karband review process, and provide verified loading, revocation, and execution isolation. The plan at `a1758631` is approved and all three tasks are pending. None of those runtime changes has shipped.

## Revised intent

### What

- Make community skills advisory-only in Karband. Stages 00 and 01 may suggest a skill when it has a concrete benefit. Present its canonical upstream source, the exact revision when known, and its reason for use. Explain that even official sources and passing scans can carry harmful content, and that the user chooses, reviews, and installs any recommendation independently.
- Disable community skill downloads, installs, updates, and automatic use across Karband's stages, agents, install, upgrade, and sync paths. A manifest entry, a missing skill, or a user accepting a recommendation never triggers acquisition. Remove the install behavior from the old `prepare` entry points and `upgrade --prepare`; guide people toward independent installation instead. Retain compatibility flags only where they safely preserve existing automation without acquiring skills.
- Ensure normal Karband workflows run in a fresh client with no community skills. Explore, Grill, specification, implementation, and editorial guidance use Karband's own stage contracts. Keep shipped Karband stage adapters and repository-authored skill projections separate from community recommendations.

### Why

Leaderboard manipulation, compromised upstream releases, and malicious instructions make automatic acquisition a poor default. Removing Karband from the acquisition and activation path gives users an explicit decision and eliminates the installer and registry dependency from ordinary workflow. Keep this policy until the user approves a different approach based on a reliable source and review process.

### Non-goals

Vendoring third-party bundles; a Karband quarantine, review service, revocation system, or helper sandbox; installing or integrating OpenSpec; cleaning up existing community skill directories on the user's behalf; changing the separately approved checkout-trust removal; publishing a release.

### Assumptions

- Use the existing exact source records as recommendation metadata where useful. A missing or unknown revision is labeled as such. Popularity and passing audits are not assurances. Normal stages do not query a community registry or fetch skill contents.
- A user installs a chosen skill independently using their client or the upstream distribution instructions. Accepted suggestions do not change project settings or execute an install command. Existing user files and installs are preserved, and client-managed global discovery remains outside Karband's control.
- Preserve the README guidance to use the latest stable Karband release for security fixes. Preserve release verification, tracker setup, and built-in workflow binding behavior.
- Reuse the confirmed project model plan and follow Karband through implementation, verification, and final acceptance. The existing implementation handoff still applies.

### End-to-end evidence

Use disposable fresh and upgraded clients with no community skill directories, plus a client with a harmless user-installed skill. Exercise install, upgrade, sync, legacy preparation commands and stages 00 and 01 with skill acquisition blocked. Check that a relevant recommendation shows its source and caution, a recommendation acceptance writes no manifest or skill files, the workflow proceeds without external skills, and existing user-managed files are unchanged. Verify that the only projected skills are the existing Karband or project-owned adapters. Remove the disposable clients afterward.

## Effect on earlier decisions

Approval replaces the reviewed bundle and managed activation design and supersedes its unstarted task plan. Keep the earlier investigation, reviews, approved decision records, and README note. Revise existing contracts that require community skill preparation, source installs, or a generated TDD override before implementing this policy.

## Decision

The user responded “continue implement it” on 2026-12-23 after the choice was presented at `a4a544b5`. The confirmation command rejected this as insufficient to record complete-intent approval. The formal decision remains pending.
