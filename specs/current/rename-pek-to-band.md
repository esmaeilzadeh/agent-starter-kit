# Specification: rename pek → ask and part-engineering → _band

## Status

CURRENT

## Goal

The public band CLI is `./band`. The band package directory is `_band/`. No live `pek` dispatcher or `part-engineering/` tree remains.

## Non-goals

Changing script behavior under `_band/scripts/` beyond path renames. Rewriting historical `work/pek-cli` / `work/rename-pek-to-ask` intent text.

## Behavior

- Root dispatcher file is `ask` (Agent Starter Band).
- Protocol, scripts, tests, and band-author docs live under `_band/`.
- `install-band` / `upgrade-band` copy and refresh `ask` and `_band/`.
- ADRs and living docs say `ask` / `_band/`, not `pek` / `part-engineering/`.

## Acceptance criteria

- Root `ask` exists and help text names Agent Starter Band.
- Directory `_band/` exists; `part-engineering/` does not.
- Band tests and docs do not invoke `./pek` or `part-engineering/` as current paths.
- `./band verify` passes.

## Source intent

`work/rename-pek-to-ask/intent.md`
