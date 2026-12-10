# Ask local tracker context

- **`.band/tracker.md`** — public tracker *type* and URL. Safe to commit. The setup wizard writes this.
- **`.band/tracker-context.md`** — current epic/story. Gitignored. Do not commit.
- **`.band.env`** (repo root) — legacy migration input. Gitignored; migrated credentials are stored outside the checkout. Start from `.band.env.example` only for public tracker settings.

Agents must not run `./band setup` (human-only, needs a TTY).

For safe install and upgrade, credential migration, verifier environment
allowlisting and private logs, see the band's [client security guide](../_band/docs/client-security.md).
