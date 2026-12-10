# Root `ask` dispatcher (not generic scripts/)

Humans and agents invoke band scripts via a single root command named `ask` (Agent Starter Band). Implementation stays under `_band/scripts/` and `_band/skills/`. The name is band-specific so it does not collide with a product `scripts/` directory. `install-band` / `upgrade-band` copy and refresh `ask` as band-owned adapter, alongside `AGENTS.md` and `.cursor/`.
