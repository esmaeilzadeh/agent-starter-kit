# /00-explore clones the repo multiple times

- **Status:** parked (not live; no `agent/*`)
- **Found during:** free chat after `/00-explore` (NN demo); diagnosis 2026-09-12
- **Tracker:** https://github.com/esmaeilzadeh/agent-starter-kit/issues/43
- **Start later:** new session, `./band start-work explore-clone-fanout`
- **First stage:** 01 Grill if dest stays ownable; 00 only if naming/UX is still foggy

## Why

`/00-explore` is a band protocol stage. It does not clone this repo. Extra clones come from Cursor treating “explore” as its built-in Explore subagent (parallel isolated worktrees/cloud clones), dual command+skill projection, `./band prepare` running `npx skills add` four times against the same `mattpocock/skills` pin, and wayfinder/research spawning background agents.

## Proposed What (unapproved)

- Rename command/skill away from `explore` (e.g. `/00-chart`).
- Tell 00 not to launch runtime Explore / Task / background agents unless asked.
- Fetch each pinned skill source once during `./band prepare`.

## Note

Durable repository card mirrored by the GitHub issue above.
