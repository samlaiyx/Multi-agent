from __future__ import annotations

import json
from dataclasses import asdict

from shared.protocol import TaskSpec


def build_claude_plan_prompt(task: TaskSpec) -> str:
    return f"""你是 Claude Code，担任规划者角色。

任务：
{json.dumps(asdict(task), indent=2, ensure_ascii=False)}

请分析这个任务并创建规划。只返回 JSON 对象，使用以下结构：

{{
  "summary": "规划的简要总结",
  "boundaries": ["范围内的内容", "范围外的内容"],
  "risks": ["潜在风险 1", "潜在风险 2"],
  "steps": ["步骤 1", "步骤 2", "步骤 3"],
  "tests": ["测试要求 1", "测试要求 2"],
  "regression_checks": ["回归检查 1", "回归检查 2"]
}}

重要：只返回上面的 JSON 对象，不要其他文本或 markdown 格式。请用中文填写所有字段内容。"""


def build_codex_execute_prompt(task: TaskSpec, plan: dict) -> str:
    return f"""你是 Codex，担任执行者角色。

任务：
{json.dumps(asdict(task), indent=2, ensure_ascii=False)}

规划：
{json.dumps(plan, indent=2, ensure_ascii=False)}

按照规划执行，保持改动最小化，运行测试。只返回 JSON 对象，使用以下结构：

{{
  "changed_files": ["file1.py", "file2.py"],
  "commands_run": ["pytest", "python -m unittest"],
  "notes": "执行的简要说明"
}}

重要：只返回上面的 JSON 对象，不要其他文本或 markdown 格式。请用中文填写所有字段内容。"""


def build_claude_review_prompt(task: TaskSpec, plan: dict, execution: dict) -> str:
    return f"""你是 Claude Code，担任审查者角色。

任务：
{json.dumps(asdict(task), indent=2, ensure_ascii=False)}

规划：
{json.dumps(plan, indent=2, ensure_ascii=False)}

执行结果：
{json.dumps(execution, indent=2, ensure_ascii=False)}

检查边界、测试和回归。只返回 JSON 对象，使用以下结构：

{{
  "approved": true,
  "summary": "审查的简要总结",
  "risks": ["剩余风险 1", "剩余风险 2"]
}}

重要：只返回上面的 JSON 对象，不要其他文本或 markdown 格式。请用中文填写所有字段内容。"""
