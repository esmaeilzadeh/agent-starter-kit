# Kit lives only under _band/ (no generic-name collision)

The kit package is `_band/` only: protocol, Guide/Spec, agents, policies, templates, skills, **kit scripts**, **kit self-tests**, and **band-author docs**.

Root adapter: `band` (Karband dispatcher; ADR-0012), `AGENTS.md`, `.cursor/`.

Product owns `docs/`, `scripts/`, `tests/`, `src/`, and all other generic names. `install-band` / `upgrade-band` never overlay those.

`specs/` and `work/` remain at repo root as **product engineering state** (kit convention, created by `start-work`), not kit code — not nested under `_band/` so upgrades do not rewrite product history.

Rejected: wrapping the app in an outer kit directory; a multi-project factory.
