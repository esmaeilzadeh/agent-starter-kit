# install-band.sh overlays without touching consumer docs/

Template clone remains primary. Optional overlay (`./band install`, implementation `install-band.sh`) copies the band package (`_band/`, including band scripts) plus `.agents/band/`, complete `.cursor/`, merge-safe `AGENTS.md`, and root `ask`. It never touches consumer `docs/`, `scripts/`, `tests/`, or app `src/` by default. By default it runs prepare + sync (`--skip-prepare` for air-gap). Conflicts refuse unless `--force`; `--dry-run` supported; no interactive prompts on the agent path.
