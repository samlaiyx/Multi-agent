from __future__ import annotations

import json
from dataclasses import asdict

from shared.protocol import TaskSpec


def build_claude_plan_prompt(task: TaskSpec) -> str:
    return (
        "You are Claude Code acting as planner. "
        "Return strict JSON with keys: summary, boundaries, risks, steps, tests, regression_checks.\n"
        f"TASK={json.dumps(asdict(task), ensure_ascii=False)}"
    )


def build_codex_execute_prompt(task: TaskSpec, plan: dict) -> str:
    return (
        "You are Codex acting as executor. "
        "Follow the plan, keep changes minimal, run tests, and return strict JSON with keys: changed_files, commands_run, notes.\n"
        f"TASK={json.dumps(asdict(task), ensure_ascii=False)}\n"
        f"PLAN={json.dumps(plan, ensure_ascii=False)}"
    )


def build_claude_review_prompt(task: TaskSpec, plan: dict, execution: dict) -> str:
    return (
        "You are Claude Code acting as reviewer. "
        "Check boundaries, tests, regression, and return strict JSON with keys: approved, summary, risks.\n"
        f"TASK={json.dumps(asdict(task), ensure_ascii=False)}\n"
        f"PLAN={json.dumps(plan, ensure_ascii=False)}\n"
        f"EXECUTION={json.dumps(execution, ensure_ascii=False)}"
    )
