# Canonical protocol under `.agents/band/` and Git-flow

Stage contracts, bindings, and verification core live under `.agents/band/`.
`./band sync` reads that tree. `_band/agents/*.md` and `_band/bindings/` (except
consumer `models.yaml`) are pointers. Consumer overlays: `.agents/band.local/`.
Upgrade refreshes `.agents/band/` as one band-owned unit.

Git-flow: `develop` is the integration branch; `agent/<work-id>` starts from
`develop`; protected `main` is releasable (human merge, tag, push). Policy:
`_band/policies/git-flow.md`. Optional in-workstream task worktrees: one writer,
fast-forward only — `_band/policies/worktree.md`.

Supersedes the protocol-SoT claim in ADR 0005 (`_band/agents/` as SoT).
