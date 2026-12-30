# Specification challenge

## Model

Independent Codex assignment `transition_spec_challenge`, using the active inherited Codex settings. The saved review role resolves to `gpt-6.1-sol` high. The actual model and effort identifiers were unavailable to the reviewer.

## Specification

`specs/current/guarded-plan-transition.{md,json}` at `a2d219f0`. Canonical spec digest `0c17eef270c61105230e0639cdcde455e5a96d88cad8bdef8f9932cbb8e774bd`.

## Findings

Exercise an old and new case with the same ID and verify the retired binding still selects the old plan. Verify that stale and invalid replacements leave source, admission and authority intact. Test the review's graph digest independently of the test plan digest. Exercise refusal of attempted tasks that appear pending, and require agreement between the reviewed contract and the checkpoint before dispatch. Exercise interrupted publication and verify the old records remain reachable.

## Challenge verdict

PASS. All four criteria derive from the approved intent and are observable through disposable public CLI journeys. Each criterion requires an end-to-end case. The challenge found no additional human decision.
