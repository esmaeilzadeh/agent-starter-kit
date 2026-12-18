# Shared defaults and client ownership

The independent Git checkout at `${XDG_DATA_HOME:-~/.local/share}/askit/kit/`
owns kit scripts, Markdown skills, stage contracts, bindings, policies, templates,
and optional UI files. Update it once from a reviewed revision; every bound
repository uses it. Shared updates preserve client files.

## Managed client binding

- `.ask/binding.json`: portable explicit opt-in and schema version.
- `ask`: compatibility forwarder to `askit` (omitted in an AskIt source project).
- Managed workflow blocks in `AGENTS.md`, existing `AGENTS.override.md`, and
  `.claude/rules/askit.md`; surrounding human text stays client-owned.
- Minimal native skill/agent/command adapters and the Cursor startup rule.
- Only AskIt handlers in `.cursor/hooks.json` and `.codex/hooks.json`.
- The bounded AskIt cache/secret ignore block in `.gitignore`.

Commit bindings and portable adapters. `askit sync` or `askit upgrade` refreshes
adapters, including resolved native model metadata. Edited managed files cause a
collision diagnostic rather than being overwritten. `askit unbind` removes only
managed content and preserves project records and unrelated hooks/instructions.

## Client-owned

- `.agents/ask.local/session.md`: project flow/session additions.
- `.agents/ask.local/stages/<stage>.md`: stage/skill customizations.
- `.agents/ask.local/skills/<name>/SKILL.md`: custom skills or additions to existing kit skills.
- `.agents/ask.local/skills/manifest.yaml`: selected pinned dependencies.
- `.agents/ask.local/bindings/models.yaml`: role, stage, pool and effort mappings.
- `.agents/ask.local/policies/`: additions alongside required shared policies.
- `.agents/ask.local/verification/presets/`: verification preset overrides.
- `.agents/verification.yaml`, `work/`, `specs/`, product code and documentation.
- Unrelated editor rules, hooks, skills, settings, and agents.

Skill and flow additions supplement shared instructions; configuration overrides
take precedence over shared defaults. Workstream model records
retain their existing precedence. Migration copies legacy settings into missing
project overlays, preserves existing overlays, removes only proven unmodified
kit files, and leaves ambiguous/edited leftovers for review. It never stages
client deletions or rewrites history.

When binding an AskIt source checkout to a separately frozen installation, the
source scripts and native adapter files remain product code. Only instruction
pointers and the opt-in marker are installed; record the frozen revision and
location before enabling dogfooding, as required by root `AGENTS.md`.
