# AGENTS.md

This repository stores three local runnable solutions for orchestrating Codex and Claude Code.

## Global repository rules
- Every change must explicitly describe scope, risk boundary, rollback idea, and affected files.
- Every change must include tests or explain why tests are not needed.
- Every change must include regression verification notes.
- Every change must include review notes before completion.
- Keep the three solutions isolated under their own directories.
- Prefer minimal changes over broad refactors.
- Never silently skip test failures.

## Required delivery checklist for any future change
1. Problem statement.
2. Boundary and non-goals.
3. Files changed.
4. Tests added or updated.
5. Regression commands run.
6. Review summary.
7. Remaining risks.

## Solution layout
- `solutions/01_mvp_file_bus`: simplest file-bus supervisor.
- `solutions/02_event_driven`: event-driven state machine supervisor.
- `solutions/03_service_orchestrator`: local HTTP service orchestration demo.

## Local expectation
All three solutions must stay runnable locally in mock mode by default.
