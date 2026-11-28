# Kit-owned vs consumer-owned paths

Version tags: use explicit kit releases as Git tags `vMAJOR.MINOR.PATCH` (or annotated tags pointing at a release commit). `./ask upgrade --version <tag-or-sha>` refreshes from an explicit version — never blind `main`.

Client repositories Git-ignore installed kit files. Run `askit` in each clone or worktree to install them locally.

## Kit-owned (safe to refresh on upgrade)

- `.agents/ask/` (stages, bindings, verification presets)
- Generated `.agents/skills/kit-*/SKILL.md` (reserved ASK stage namespace)
- `_ask/agents/*.md` pointers **except** `*.local.md`
- `_ask/guide/` modules
- `_ask/skills/manifest.yaml` (default pins for a new project)
- `_ask/spec/` modules
- `_ask/templates/`
- Stock `_ask/policies/*.md` when the consumer has not replaced the policy tree
- `_ask/scripts/*.sh`
- `_ask/tests/`
- `_ask/docs/` (kit-author ADRs, demo, research)
- `_ask/cursor-commands/` (session-mode Cursor commands; `./ask sync` copies into `.cursor/commands/`)
- `_ask/bindings/` pointers **except** consumer `models.yaml`
- Generated `.cursor/` projections (skills/commands/hooks wrappers and `.cursor/agents` produced by sync)
- Generated `.claude/agents/`, `.codex/agents/`, and `.opencode/agents/` (from `./ask sync`)
- Stock kit Cursor rules under `.cursor/rules/` **except** `.cursor/rules/local/` (e.g. bootstrap, commit-step-discipline)
- Root `ask` dispatcher
- Monolith stubs (`ai-agent-engineering-guide.md`, `ai-agent-starter-kit-spec.md`)

## Consumer-owned (never clobber by default)

- Policies when customized (or a local policy overlay tree)
- Client text in `AGENTS.md`, `AGENTS.override.md`, and `.claude/rules/askit.md` (the installer appends only the managed workflow block)
- Other Claude Code rules and `CLAUDE.md`
- Unrelated events and handlers in `.cursor/hooks.json` and `.codex/hooks.json`
- `.cursor/rules/local/`
- `.agents/ask.local/skills/manifest.yaml` (skill pins)
- `.agents/ask.local/bindings/models.yaml` (optional project model settings)
- `.agents/ask.local/stages/<stage>.md` (optional stage overrides)
- `.agents/verification.yaml` (committed CheckPlan; scaffold/upgrade leave it)
- Product `docs/`, `scripts/`, `tests/`, `src/`
- Product `specs/`, `work/` (engineering state)
- Prepared `.agents/skills/` bodies outside reserved `kit-*` children (regenerated; gitignored)

Commit project settings under `.agents/ask.local/`. In a kit checkout that has not been installed, copy the default manifest there before editing project pins. Rerun the updated installer
for an existing project to copy its legacy settings out of `_ask/`. Existing
files in `.agents/ask.local/` take precedence.

## Related

- ADR-0011 kit namespaced / no collision
- ADR-0012 root `ask` dispatcher
- ADR-0009 kit upgrade and overrides
- `./ask upgrade` / `./ask sync` (scripts remain under `_ask/scripts/`)
