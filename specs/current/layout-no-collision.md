# Specification: namespace kit off generic product folders

## Status

CURRENT

## Goal

Kit scripts, kit tests, and band-author docs live under `_band/` so a product can keep its own `docs/`, `scripts/`, and `tests/`.

## Non-goals

Factory/wrap layouts. Renaming `specs/` or `work/`.

## Behavior

- Kit package is `_band/` only (ADR-0011).
- `install-band` / `upgrade-band` never overlay consumer `docs/`, `scripts/`, or `tests/`.
- Root adapter stays `band`, `AGENTS.md`, `.cursor/`.

## Acceptance criteria

- `_band/scripts/`, `_band/tests/`, `_band/docs/` exist.
- Root `scripts/` is not the kit script tree.
- `test-install-band-apply.sh` and `test-install-band-dry-run.sh` pass.
- `./band verify` passes.

## Source intent

`work/layout-no-collision/intent.md`
