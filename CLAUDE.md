# CLAUDE.md

## Purpose
This repository is for learning how Codex and Claude Code can collaborate locally with increasing sophistication.

## Hard constraints
- Keep architecture progressive: MVP -> event-driven -> service orchestrator.
- Each solution must have its own README, prompt guide, demo runner, and tests.
- Any logic change must keep `scripts/run_all_tests.py` passing.
- Any logic change must keep `scripts/run_all_demos.py` runnable.
- Runtime artifacts belong under each solution's `runtime/` directory.
- Shared protocol and gateways belong under `shared/`.

## Change policy
For every modification:
- explain the boundary of the change,
- explain why it is safe,
- run tests,
- run regression demos if behavior changed,
- include a short review summary.

## Coding policy
- Use Python standard library only.
- Keep files small and readable.
- Prefer explicit JSON artifacts over hidden magic.
