# Workflow references

The reference interface resolves one exact immutable item revision at a time.
It never falls back to the current branch, latest revision, or a shortened Git
prefix. Numeric identities include their owner and parent context; malformed,
missing, ambiguous, unsupported, and incomplete requests return a scoped JSON
diagnostic.

```sh
./band refs show shorter-hashes/spec/1/plan/1/task/8/test/1@1
./band refs show shorter-hashes/spec/1/plan/1/task/8/test/1@1 --integrity
./band refs show demo/snapshot/1@1 --include schema --select tests.id=WB-001 --payload-only
./band refs status
./band status --references
```

Ordinary `show` output includes the selected payload, numeric revision, owner,
type, profile, and named numeric parents. `--integrity` adds the verified
digests and shared snapshot identifier. Status reports a coherent project
inventory generation; an unsupported external ref change or missing owner
authority yields `incomplete` instead of a partial success.

For JSON sources, repeat `--include FIELD`, `--select ARRAY.KEY=VALUE`, and
`--map-entry OBJECT=KEY` to return only the requested top-level fields, array
records, or map entries. The command verifies the complete pinned source before
projecting it, preserves JSON number values, and refuses duplicate or missing
matches. `--section`, `--task-row`, and `--yaml-task` select exact Markdown
sections/rows or YAML task blocks. `--payload-only` emits the selected JSON or
text without repeating the response envelope; the reference in the request
continues to identify the verified source. `--blank-line` adds a blank line to
text output when needed. Omitting projection options keeps the full payload.

Impact compares two saved complete capture objects. The candidate must still
match the live cooperating-repository inventory when assessed. Refresh its
capture after publishing decisions: decision-only metadata preserves the
approved semantic generation, while the exact ref/movement snapshot changes.
The existing decisions still apply; a fresh capture requires no new approval.
Updates to existing inner-task refs stay outside project context. Physical
namespace creation/removal or packed-ref rewrites can conservatively require a
fresh snapshot even when the approved semantic generation is unchanged.

```sh
./band refs impact --source /tmp/source-capture.json --candidate /tmp/current-capture.json
```

Decision evidence must name exact old/new revisions, context generation,
reviewer, coordinator, every examined input path, and the declared required
paths. The command checks the context and attribution and leaves unresolved
decisions at `reassess`; it never rewrites consumer pins.

## Explicit legacy migration

Migration reads `work/<owner>/references/migration.json`, whose schema is
`band-reference-migration/v1`. Each entry must explicitly name the old reference,
new logical ID, immutable full Git commit and repository-relative source path,
stable item ID, and comparison profile. `source_sha256` may pin the source
bytes as an additional check. The original record is left untouched. Mappings
are retained inside the trusted owner catalog with source provenance. No
historical revisions, reviews, or executions are inferred.

```json
{
  "schema": "band-reference-migration/v1",
  "owner": "demo",
  "mappings": [{
    "legacy_reference": "plan-legacy-id",
    "logical_id": "demo/spec/1/plan/1/item/2",
    "snapshot": {"commit": "<full-commit-id>", "path": "work/demo/plan.json"},
    "item_id": "plan-item-2",
    "profile": "structured-item/1"
  }]
}
```

Exports contain the trusted catalog bytes, a Git bundle for its authority ref
and immutable object closure, and checksummed metadata. Import verifies the
bundle and every catalog entry against an already registered local authority
ref. A copied bundle or manifest cannot establish or replace that authority;
source-only transfers require the coordinator's reviewed registration process.
Identical imports are no-ops. Conflicting, incomplete, or unavailable history
is refused.

## Experiment runs

`./band record-run` retains its dirty-tree, exact-HEAD, and config checks. New
run manifests and summaries use `eval-run-meta/v2` and carry a numeric
`repository-runs/run/<n>@1` reference. Full source commit and digest bindings
live once in `results/references/integrity.json`, anchored by
`refs/band/references/repository-runs`. Existing `eval-run-meta/v1` records and
registry rows remain readable without rewriting.

`start-work` publishes `agent/<work-id>` refs while holding the persistent
Git-common-directory `ask-locks/references.lock` followed by
`band-locks/references.lock`, shared with project capture and catalog
publication so old and renamed clients serialize. Repository commands migrate
the allowlisted `refs/ask/{accepted-tests-history,accepted-tests,evidence,
inner-loop,quarantine,references,source-recovery,test-candidates}/...` refs to
`refs/band/...` in one Git transaction. Existing identical targets are safe;
divergent targets or unknown namespaces stop without deleting either ref.
Legacy lock files remain so older clients coordinate during rollout. It still
branches from `develop` and refuses dirty trees before creating a ref.
