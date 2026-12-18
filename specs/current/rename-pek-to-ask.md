# Specification: rename pek → ask and part-engineering → _band

## Status

CURRENT

## Goal

The public kit CLI is `./band`. The kit package directory is `_band/`. No live `pek` dispatcher or `part-engineering/` tree remains.

## Non-goals

Changing script behavior under `_band/scripts/` beyond path renames. Rewriting historical `work/pek-cli` / `work/rename-pek-to-ask` intent text.

## Behavior

- Root dispatcher file is `band` (Karband).
- Protocol, scripts, tests, and band-author docs live under `_band/`.
- `install-band` / `upgrade-band` copy and refresh `band` and `_band/`.
- ADRs and living docs say `band` / `_band/`, not `pek` / `part-engineering/`.

## Acceptance criteria

- Root `band` exists and help text names Karband.
- Directory `_band/` exists; `part-engineering/` does not.
- Kit tests and docs do not invoke `./pek` or `part-engineering/` as current paths.
- `./band verify` passes.

## Source intent

`work/rename-pek-to-ask/intent.md`
