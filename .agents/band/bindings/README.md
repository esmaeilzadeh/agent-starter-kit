# Bindings

Portable stage roles and Review pools live in `models.defaults.yaml`. Vendor slugs live in `runtimes/<id>.yaml`. `./band sync` writes `.cursor/agents`, `.claude/agents`, and `.codex/agents`.

Do not put slugs in `.agents/band/stages/*.md` or in `models.defaults.yaml`.

## Overrides (first hit wins)

1. `work/<work-id>/models.yaml` — used at spawn time (set `BAND_WORK_ID` when you want sync to bake it)
2. Env / `.band.env`: `BAND_MODEL_07_REVIEW=diverse` or `BAND_MODEL_07_REVIEW_CURSOR=claude-sonnet-5`
3. Project settings in `.agents/band.local/bindings/models.yaml` (optional). If absent, Karband reads the legacy `_band/bindings/models.yaml`.
4. `models.defaults.yaml` (role or pool)
5. `runtimes/<id>.yaml` (slug)

Project model decisions are stored separately under `model_plans.<runtime>` in
`.agents/band.local/bindings/models.yaml`. A runtime proposal in its binding is
unconfirmed until a complete project selection is explicitly submitted. The
submission validates each native model and, for Codex, each effort against
current authenticated capability evidence. A confirmed project selection is
inherited by new workstreams for that runtime; explicit workstream and legacy
choices retain precedence. Other repositories and runtimes keep separate
consent. Copying project configuration seeds the unconfirmed proposal only; it
does not create a submitted decision.

An unqualified slug applies only to the runtime being generated.
The workstream overlay is checked before ambient model variables, so an exact
saved stage choice cannot be replaced by the environment. Grill records the
complete resolved table under `model_plan`; only exact stage exceptions belong
in the runtime-specific overlay. Role-based defaults stay dynamic.

## Consumer `models.yaml` example

```yaml
risk: LOW
07-review: cheap
cursor:
  01-grill: grok-4.6
```

## Workstream `work/<id>/models.yaml` example

```yaml
risk: HIGH
07-review: diverse
```

## Confidence consultation capabilities

`confidence_escalation` entries are ordered candidate native names, with optional
`@effort`. The central dispatcher is `model-decisions.py decide`; policy lives at
`_band/policies/workflow.md#model-confidence-escalation`. Runtime entries require
current-session native catalog and effort evidence before dispatch. Claude names
remain candidates until verified by that runtime; Cursor/OpenCode have no
configured verified ladder. Classify decision requests with `uncertainty_kind`:
`facts` returns `investigate` before confidence or model selection; `judgment`
uses the ladder. Human preferences and authority go directly to the human.
Consultation can report `uncertainty_kind: facts` to request further investigation.
Availability failures advance to the next permitted
rung and exhaustion reports the precise reason to the coordinator.

The runtime binding supplies that code agent's default ladder. A user can replace
it in project settings or `work/<work-id>/models.yaml` with an ordered,
runtime-specific list:

```yaml
confidence_escalation:
  codex:
    - gpt-6.1-sol@high
    - gpt-6-astra@medium
```

Workstream settings take precedence over project settings, which take precedence
over the runtime default. Model names are native to the selected code agent;
the dispatcher does not translate or assume another agent's model names.
