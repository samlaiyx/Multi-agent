from __future__ import annotations

import json
import os
import subprocess
from dataclasses import asdict
from pathlib import Path
from typing import Any, Protocol

from shared.prompt_builders import build_codex_execute_prompt, build_claude_plan_prompt, build_claude_review_prompt
from shared.protocol import TaskSpec


class AgentGateway(Protocol):
    def create_plan(self, task_id: str, task: TaskSpec) -> dict[str, Any]: ...
    def execute_plan(self, task_id: str, task: TaskSpec, plan: dict[str, Any]) -> dict[str, Any]: ...
    def review_execution(
        self, task_id: str, task: TaskSpec, plan: dict[str, Any], execution: dict[str, Any]
    ) -> dict[str, Any]: ...


class MockGateway:
    def __init__(self, cwd: Path):
        self.cwd = cwd

    def create_plan(self, task_id: str, task: TaskSpec) -> dict[str, Any]:
        return {
            "task_id": task_id,
            "planner": "claude-mock",
            "prompt": build_claude_plan_prompt(task),
            "steps": [
                "understand task",
                "set boundaries",
                "define execution steps",
                "define review checkpoints",
            ],
        }

    def execute_plan(self, task_id: str, task: TaskSpec, plan: dict[str, Any]) -> dict[str, Any]:
        return {
            "task_id": task_id,
            "executor": "codex-mock",
            "prompt": build_codex_execute_prompt(task, plan),
            "changed_files": ["demo.py", "tests/test_demo.py"],
            "commands_run": ["pytest", "python -m unittest"],
            "notes": "Mock execution completed",
        }

    def review_execution(self, task_id: str, task: TaskSpec, plan: dict[str, Any], execution: dict[str, Any]) -> dict[str, Any]:
        return {
            "task_id": task_id,
            "reviewer": "claude-mock",
            "prompt": build_claude_review_prompt(task, plan, execution),
            "approved": True,
            "summary": "Mock review passed with tests and regression noted",
        }


class RealCliGateway:
    def __init__(self, cwd: Path):
        self.cwd = cwd
        self.claude_plan_cmd = os.environ.get("CLAUDE_PLAN_CMD", "claude -p")
        self.claude_review_cmd = os.environ.get("CLAUDE_REVIEW_CMD", "claude -p")
        self.codex_exec_cmd = os.environ.get("CODEX_EXEC_CMD", "codex exec")

    def _run_json(self, command: str, prompt: str) -> dict[str, Any]:
        full_cmd = f"{command} {json.dumps(prompt, ensure_ascii=False)}"
        completed = subprocess.run(full_cmd, shell=True, cwd=self.cwd, check=True, capture_output=True, text=True)
        text = completed.stdout.strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"raw": text, "command": full_cmd}

    def create_plan(self, task_id: str, task: TaskSpec) -> dict[str, Any]:
        return self._run_json(self.claude_plan_cmd, build_claude_plan_prompt(task))

    def execute_plan(self, task_id: str, task: TaskSpec, plan: dict[str, Any]) -> dict[str, Any]:
        return self._run_json(self.codex_exec_cmd, build_codex_execute_prompt(task, plan))

    def review_execution(self, task_id: str, task: TaskSpec, plan: dict[str, Any], execution: dict[str, Any]) -> dict[str, Any]:
        return self._run_json(self.claude_review_cmd, build_claude_review_prompt(task, plan, execution))


def gateway_for_mode(mode: str, cwd: Path) -> AgentGateway:
    if mode == "real":
        return RealCliGateway(cwd=cwd)
    return MockGateway(cwd=cwd)
