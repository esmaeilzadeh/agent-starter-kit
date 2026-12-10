# Later work

Not a live workstream. `./band status` lists committed cards from `develop` (or `origin/develop` when needed), regardless of the current checkout; `README.md` is skipped. `--later-only` prints only that block. `--work-only` prints only workstreams.

Cards are durable coordination state. Commit them to `develop` (or the
repository's configured Git-flow integration branch) and mirror each card to
the configured issue tracker. Do not merge a card directly into protected
`main`.

When a second job appears **during** a running work:

1. Copy `_band/templates/later-work.md` to `.later/<slug>.md`.
2. Create or update its tracker issue.
3. Publish the card to the integration branch without starting a second workstream.
4. Stay on the current `work/<id>/`. Do not run `./band start-work` for the new id in this session unless the human explicitly sequences another job.
5. Later: new session → `./band start-work <id>` → Explore / Grill / …
