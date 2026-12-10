# Modular Guide/Spec live under _band/ (not docs/)

Guide and Build Spec split into coarse numbered modules under `_band/guide/` and `_band/spec/`, with short stubs at the old monolith paths. We rejected root `docs/guide|spec` because this repository *is* the starter-band template and may install into existing product repos that already own `docs/`. A generator-only layout could use `docs/`; install-into-existing requires a band-namespaced tree.

## Consequences

- One layout for design repo, template clone, and overlay install
- Consumer project docs stay free of band collisions
- `_band/` holds both protocol runtime files and conceptual/spec modules
