# Shared repository sync with mixed AskIt versions

## Destination

Stop ordinary sync from producing alternating Git changes when contributors use different AskIt installations.

## Evidence

- In a disposable Git project, installed the binding with v2.1.3 and committed it. Ran and committed sync with v2.1.4, v2.1.3, and v2.1.4 in sequence. Every sync changed the tracked `ask` wrapper. The newer release added installation guidance and the older release removed it.
- Repeated with v2.2.0 and v2.2.1 and a committed `work/example/models.yaml` setting the Codex Explore model to `gpt-6-astra`. With `ASK_WORK_ID=example` in both installations, every alternating sync changed `.codex/agents/kit-00-explore.toml`, switching the model between `gpt-6-astra` and `gpt-6.1-sol`.
- `README.md` and `_ask/OWNED-PATHS.md` instruct clients to commit portable adapters. They describe sync as regenerating them from the shared installation, including model metadata. The v1 binding records a schema only.

## Approved decision on skill ownership

- When Explore identifies a skill for a workstream, record why it would help in that workstream's Explore map.
- When the human approves adding a community skill, commit its source, skill name, and pinned revision in the repository's `.agents/ask.local/skills/manifest.yaml`. The pin is repository-wide. Developers run `askit prepare` to install the pinned skill into their local checkout. The installed copies stay out of Git.
- Commit repository-authored skills under `.agents/ask.local/skills/<name>/SKILL.md`.

## Handoff to Intent

The sync version policy is open. An AskIt version pin makes adapter upgrades a deliberate commit and contributors need the pinned version to regenerate them. Local generation lets contributors sync with their own versions and accept different local adapter behavior. It requires a migration for generated files already tracked. An upgrade-only policy permits a newer installation to refresh tracked adapters and rejects sync from an older installation. Preserve the approved skill ownership under any of these policies.

Both experiments used the local Git release tags in disposable checkouts. Package distribution and a migration have yet to be verified. Merging `develop` at `6f0aef5` brought the source repository binding into this branch. AskIt stage intake now requires renewed checkout trust.
