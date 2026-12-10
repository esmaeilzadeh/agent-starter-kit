# Codex integration

Run `karband sync` after changing project skill or model mappings. Client skills
under `.agents/skills/` and agents under `.codex/agents/` are small forwarding
adapters: they run `karband stage <stage>` to load Markdown from the independent
home-folder installation, then apply `.agents/band.local/stages/<stage>.md`.
`karband session` loads the shared session plus this project's session overlay.
Defaults are never copied into the client. Shared updates preserve all project
customizations; native model metadata is refreshed explicitly with `karband sync`.

Invoke a Codex skill explicitly with `$band-00-explore`, `$band-01-grill`, and
so on through `$band-10-accept`. Cursor stage commands use `/00-explore`
through `/10-accept`. Stage gates and artifacts apply in either runtime.

## Ownership

Direct child names `band-*` in `.agents/skills/` are reserved for generated ASK
stages. The band source repository commits these projections with canonical
changes. In a client checkout, `karband` installs small portable forwarding files;
commit them with the binding and instructions. Community Skills use other names and remain ignored.
`./band prepare` rejects reserved names before invoking an installer. Install
and upgrade regenerate projections even with `--skip-prepare`.

Sync preserves unrelated skills. It cleans stale marked ASK stage directories,
and refuses unmarked reserved directories, symlinks and unexpected extra
contents in generated directories. Relocate a consumer skill out of the
reserved namespace before retrying. Edit shared defaults in the independent installation through a reviewed
update, or edit project overlays to customize one repository.

## Migrating a consumer installed before repository startup instructions

Install the desired Karband `.deb` from the GitHub Release. From the root of the
existing consumer, use the packaged launcher for the first migration:

```bash
/usr/bin/karband upgrade
```

The packaged launcher uses its own transaction and regenerates projections
while preserving the consumer manifest, Community Skills, overlays, and
verification config. Add `--prepare` to prepare project dependencies. Commit
the startup instructions in the client and open a fresh Codex session.
Subsequent binding refreshes use `karband upgrade`; shared package updates use
`/usr/bin/karband update` once. Existing `./band` calls forward to the launcher.

## Validation and manual check

`_band/tests/test-codex-skill-parity.sh` checks all eleven stages, overlay parity,
repeat generation, ownership protection, preparation namespace validation,
client Git ignore rules and isolated install/upgrade flows.

In a Codex session that has refreshed repository skills, inspect the skill
selector and invoke `$band-00-explore`. Check that it loads the generated
contract and follows its artifact and human-decision gates. Live UI discovery
and custom-agent spawning remain manual checks; shell tests cover generated
files and CLI behavior.

Runtime references checked on 2026-11-28:
[Codex hooks](https://cursor.com/docs/hooks).
[skills](https://learn.chatgpt.com/docs/hooks), and
[Cursor hooks](https://learn.chatgpt.com/docs/build-skills), Automated tests execute the
configured hook commands and validate discovery files. Interactive editor
skill selection and actual model dispatch remain separate manual checks.

For launcher acquisition, trust records and recovery, see [client acquisition
and security](client-security.md).
