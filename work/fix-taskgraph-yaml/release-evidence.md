# Release v2.2.2

The human authorized acceptance, merging into both `develop` and `main`, and
publication of the next release. Both remote branches were `ae21a30d` before
integration; `v2.2.2` was unused. The change follows `README.md#releasing-the-kit`:
merge the accepted branch into both branches, create an annotated tag on main,
push branches and tag atomically, wait for package and README-pin workflows,
then pull both branches and verify the published package installation/upgrade.

Acceptance and focused/baseline verification evidence: `acceptance.md`,
`verification.json`, and `verification-reuse.md` in this directory. Release
workflow results and the published package are retained by GitHub at tag
`v2.2.2`; final publication and package-check results will be reported in the
session after they actually complete.
