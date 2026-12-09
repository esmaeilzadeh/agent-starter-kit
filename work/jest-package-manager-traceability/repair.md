# Jest traceability with pnpm and Yarn

The user reported that AskIt v2.2.1 rejected `pnpm run` and `pnpm exec jest` before Jest started, then asked to repair the same behavior for Yarn. The adapter should accept explicit test paths and collect assertion failures and passes from its existing Jest instrumentation.

The v2.2.1 and v2.2.3 validators accepted `npm run test -- src/app.spec.ts` and rejected the equivalent pnpm and Yarn declarations. The focused regression reproduced the rejection in `cfd53c7`.

The adapter now selects the lockfile, locked installation command, and Jest invocation from the declared package manager. Workstream verification uses that same selection when preparing the separate static-check checkout. The adapter still requires explicit files and uses the existing per-case evidence format.

## Verification

- All 38 traceability tests passed on candidate `1c48e2e8131a4be97e8d5b917016e82b40f633d9`.
- Real Jest 29.7.0 fixtures recorded both passing and failing cases with npm, pnpm 10.27.0, Yarn 1.22.22, and Yarn 2.4.3 and 4.9.4 using Plug’n’Play. Task-scoped runs recorded only the selected case. The fixtures covered the pnpm script and binary forms and the Yarn script, `run jest`, and `exec jest` forms.

- Public workstream verification passed with pnpm and Yarn 4 using separate static checks that require the installed Jest dependency.
- Yarn 2 returned `ENOENT` for direct `yarn exec jest` in a Plug’n’Play candidate. For Yarn 2 and later, AskIt uses `yarn run -B jest` to resolve the local binary for that declaration.
- Repository `./ask verify` on that candidate ran 45 checks. Forty-two passed. The two recovery errors caused by the absent `refs/ask/accepted-tests/continuation-recovery` reproduced on baseline `d811790`. Both shell checks that tried to create an existing `develop` branch reproduced on the baseline and passed on the candidate with a command-local `init.defaultBranch=main` setting.
- The installed launcher stopped at the checkout trust check before running verification.
