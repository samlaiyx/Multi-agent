from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from shared.agent_gateways import gateway_for_mode
from shared.protocol import ReportArtifact, TaskSpec, new_id, read_json, utc_ts, write_json


class FileBusOrchestrator:
    def __init__(self, workspace: Path, mode: str = "mock"):
        self.workspace = workspace
        self.mode = mode
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.gateway = gateway_for_mode(mode=mode, cwd=workspace)

    def run(self, task: TaskSpec) -> dict[str, Any]:
        task_id = new_id("mvp")
        task_path = self.workspace / "task.json"
        plan_path = self.workspace / "plan.json"
        result_path = self.workspace / "result.json"
        verdict_path = self.workspace / "verdict.json"
        report_path = self.workspace / "report.json"

        write_json(task_path, {"task_id": task_id, **asdict(task)})

        plan = self.gateway.create_plan(task_id=task_id, task=task)
        write_json(plan_path, plan)

        result = self.gateway.execute_plan(task_id=task_id, task=task, plan=plan)
        write_json(result_path, result)

        verdict = self.gateway.review_execution(task_id=task_id, task=task, plan=plan, execution=result)
        write_json(verdict_path, verdict)

        report = ReportArtifact(
            task_id=task_id,
            created_at=utc_ts(),
            lifecycle=["task_saved", "plan_created", "execution_finished", "review_finished"],
            summary=f"MVP flow finished in {self.mode} mode",
            files=result.get("changed_files", []),
            commands=result.get("commands_run", []),
            review_outcome="approved" if verdict.get("approved") else "rejected",
        )
        write_json(report_path, asdict(report))
        return read_json(report_path)
