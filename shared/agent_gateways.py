from __future__ import annotations

import json
import os
import re
import subprocess
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any, Protocol

from shared.prompt_builders import build_codex_execute_prompt, build_claude_plan_prompt, build_claude_review_prompt
from shared.protocol import TaskSpec
from shared.resilience import AgentCallError, RetryConfig, with_retry
from shared.observability import StructuredLogger, log_agent_call, log_agent_result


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
        self.retry_config = RetryConfig()
        self.logger = StructuredLogger("RealCliGateway")

    def _extract_json(self, text: str) -> dict[str, Any]:
        """从多种格式中提取 JSON"""
        # 1. 尝试直接解析
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # 2. 提取 ```json ... ``` 块
        match = re.search(r'```json\s*\n(.*?)\n```', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        # 3. 提取第一个 {...} 对象
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        # 4. 降级：返回原始文本
        return {"raw": text, "parse_failed": True}

    def _run_json(self, command: str, prompt: str, task_id: str, role: str) -> dict[str, Any]:
        start_time = time.time()
        log_agent_call(self.logger, command.split()[0], role, task_id)

        # 调试模式
        debug = os.environ.get("MULTI_AGENT_DEBUG") == "1"

        # 写入临时 prompt 文件
        prompt_file = self.cwd / f".prompt_{task_id}_{role}.txt"
        prompt_file.write_text(prompt, encoding="utf-8")

        if debug:
            self.logger.log_event("debug_prompt", role=role, prompt=prompt[:500], file=str(prompt_file))

        def execute():
            # 使用文件输入
            with open(prompt_file, 'r', encoding='utf-8') as f:
                completed = subprocess.run(
                    command,
                    shell=True,
                    cwd=self.cwd,
                    stdin=f,
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    errors='replace',
                    timeout=self.retry_config.timeout_seconds,
                )

            if completed.returncode != 0:
                raise subprocess.CalledProcessError(
                    completed.returncode, command, completed.stdout, completed.stderr
                )

            text = completed.stdout.strip() if completed.stdout else ""

            if debug:
                self.logger.log_event("debug_response", role=role, raw=text[:1000])

            result = self._extract_json(text)

            if debug:
                self.logger.log_event("debug_parsed", role=role, parsed=result)

            return result

        try:
            result = with_retry(execute, self.retry_config)
            duration_ms = (time.time() - start_time) * 1000
            log_agent_result(self.logger, command.split()[0], role, task_id, duration_ms, True)
            return result
        except AgentCallError as e:
            duration_ms = (time.time() - start_time) * 1000
            log_agent_result(self.logger, command.split()[0], role, task_id, duration_ms, False, str(e))
            raise
        finally:
            # 清理临时文件（调试模式下保留）
            if not debug and prompt_file.exists():
                prompt_file.unlink()

    def create_plan(self, task_id: str, task: TaskSpec) -> dict[str, Any]:
        return self._run_json(self.claude_plan_cmd, build_claude_plan_prompt(task), task_id, "planner")

    def execute_plan(self, task_id: str, task: TaskSpec, plan: dict[str, Any]) -> dict[str, Any]:
        return self._run_json(self.codex_exec_cmd, build_codex_execute_prompt(task, plan), task_id, "executor")

    def review_execution(self, task_id: str, task: TaskSpec, plan: dict[str, Any], execution: dict[str, Any]) -> dict[str, Any]:
        return self._run_json(self.claude_review_cmd, build_claude_review_prompt(task, plan, execution), task_id, "reviewer")


def gateway_for_mode(mode: str, cwd: Path) -> AgentGateway:
    if mode == "real":
        return RealCliGateway(cwd=cwd)
    return MockGateway(cwd=cwd)
