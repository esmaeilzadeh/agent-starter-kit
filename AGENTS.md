# Agent instructions

## AskIt source development

Use the installed `askit` command from `PATH` for repository workflow. Treat this checkout as the product being changed; use `./ask` to run the candidate source when testing AskIt itself. The installed runtime is separate from this checkout.

- Before repository work, run `askit session` and follow its required workflow. If setup fails, stop and report the failure.
- Before starting or resuming work, run `askit access-check`. If it fails, report the blocked path and stop until access is restored.
- For a continuation, inspect the branch, workstream artifacts, task state, and recent commits. Resume within recorded authorization; preserve explicit stops and prior approvals.
- State each outcome's route before choosing stages or skills: feature, bug fix, investigation, review, or behavior-preserving maintenance. Follow the workflow policy loaded by `askit session` for route boundaries. Reproduce a reported defect before adding a regression or changing production code.
- Start labor on a clean tree. Preserve human changes and resolve dirty paths with the human; never stash or discard them silently. Commit meaningful steps and verify changed behavior before claiming completion.
- Send meaningful progress updates at least every 60 seconds. `askit setup` is human-only.
- When publishing changes to the AskIt source repository's `main`, follow the [release procedure](README.md#releasing-the-kit).

## Workflow references

`askit session` is the active workflow source; load a stage with `askit stage <name>`. Installed clients enter [.agents/ask/session.md](.agents/ask/session.md) through repository instructions or a startup hook. Protocol source of truth is `.agents/ask/`; `_ask/` holds scripts, policies, and documentation. The historical source workflow checklist is retained in [_ask/docs/source-workflow.md](_ask/docs/source-workflow.md). See [README.md](README.md) for the human overview.
