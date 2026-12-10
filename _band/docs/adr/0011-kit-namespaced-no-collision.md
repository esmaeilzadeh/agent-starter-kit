# Band lives only under _band/ (no generic-name collision)

The band package is `_band/` only: protocol, Guide/Spec, agents, policies, templates, skills, **band scripts**, **band self-tests**, and **band-author docs**.

Root adapter: `ask` (Agent Starter Band dispatcher; ADR-0012), `AGENTS.md`, `.cursor/`.

Product owns `docs/`, `scripts/`, `tests/`, `src/`, and all other generic names. `install-band` / `upgrade-band` never overlay those.

`specs/` and `work/` remain at repo root as **product engineering state** (band convention, created by `start-work`), not band code — not nested under `_band/` so upgrades do not rewrite product history.

Rejected: wrapping the app in an outer band directory; a multi-project factory.
