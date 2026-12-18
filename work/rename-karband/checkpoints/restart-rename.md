# Agent checkpoint
updated: 2026-12-18T04:53:12+00:00
work-id: rename-karband
actor: child:restart-rename
status: running

Assignment: restart-rename (child), work ID rename-karband
Route/scope: authorized behavior-preserving naming maintenance. Product source and fixtures only in detached candidate derived from b9f8a685; no publish/install/primary-worktree changes.
Progress: commits 12dd0a8c (baseline mapping), 60726816 (review fixes), 173f0eda (historical path compatibility). `./band sync` passes; bash syntax checks pass. Focused checks pass: test_client_ignores (5), test_agent_checkpoints (7), test_agent_models (5), test_verify_scaffold, test-ask launcher, test_engineering_model_required (5). Structured-agentic-environment and agent-context-checkpoints models validate; 7/8 stored models validate, with client-workflow-hooks digest mismatch confirmed baseline.
Preservation: no pre-existing `work/**` paths/bytes changed; active digest-bound specs for agent-context-checkpoints, client-security-hardening, and client-workflow-hooks restored to exact b9f8a685 bytes. Retired `_ask/scripts/engineering_model/validation.py` reference is resolved only inside snapshot capture when the path is missing, using current regular `_band` source. No compatibility symlink/copy.
Remaining: full ./band verify and independent review pending coordinator; residual old-name and URL audit remains. Baseline verify 44/47; three known unrelated inner-loop fixture failures.
