from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from shared.agent_gateways import gateway_for_mode
from shared.protocol import ReportArtifact, TaskSpec, new_id, utc_ts, write_json


class EventDrivenOrchestrator:
    STATES = ["NEW", "PLANNED", "EXECUTING", "REVIEWING", "DONE"]

    def __init__(self, workspace: Path, mode: str = "mock"):
        self.workspace = workspace
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.gateway = gateway_for_mode(mode=mode, cwd=workspace)
        self.mode = mode
        self.events: list[dict[str, Any]] = []

    def emit(self, task_id: str, state: str, detail: str) -> None:
        self.events.append({"task_id": task_id, "state": state, "detail": detail, "created_at": utc_ts()})

    def run(self, task: TaskSpec) -> dict[str, Any]:
        task_id = new_id("evt")
        self.emit(task_id, "NEW", "task received")

        plan = self.gateway.create_plan(task_id, task)
        write_json(self.workspace / "plan.json", plan)
        self.emit(task_id, "PLANNED", "plan artifact saved")

        result = self.gateway.execute_plan(task_id, task, plan)
        write_json(self.workspace / "result.json", result)
        self.emit(task_id, "EXECUTING", "execution artifact saved")

        verdict = self.gateway.review_execution(task_id, task, plan, result)
        write_json(self.workspace / "verdict.json", verdict)
        self.emit(task_id, "REVIEWING", "review artifact saved")

        report = ReportArtifact(
            task_id=task_id,
            created_at=utc_ts(),
            lifecycle=[event["state"] for event in self.events] + ["DONE"],
            summary=f"Event-driven flow finished in {self.mode} mode",
            files=result.get("changed_files", []),
            commands=result.get("commands_run", []),
            review_outcome="approved" if verdict.get("approved") else "rejected",
        )
        write_json(self.workspace / "events.json", {"events": self.events})
        write_json(self.workspace / "report.json", asdict(report))
        self.emit(task_id, "DONE", "report saved")
        write_json(self.workspace / "events.json", {"events": self.events})
        return {"report": asdict(report), "events": self.events}
