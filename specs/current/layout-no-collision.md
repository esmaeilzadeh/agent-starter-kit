# Specification: namespace band off generic product folders

## Status

CURRENT

## Goal

Band scripts, band tests, and band-author docs live under `_band/` so a product can keep its own `docs/`, `scripts/`, and `tests/`.

## Non-goals

Factory/wrap layouts. Renaming `specs/` or `work/`.

## Behavior

- Band package is `_band/` only (ADR-0011).
- `install-band` / `upgrade-band` never overlay consumer `docs/`, `scripts/`, or `tests/`.
- Root adapter stays `ask`, `AGENTS.md`, `.cursor/`.

## Acceptance criteria

- `_band/scripts/`, `_band/tests/`, `_band/docs/` exist.
- Root `scripts/` is not the band script tree.
- `test-install-band-apply.sh` and `test-install-band-dry-run.sh` pass.
- `./band verify` passes.

## Source intent

`work/layout-no-collision/intent.md`
