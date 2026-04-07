from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from shared.agent_gateways import gateway_for_mode
from shared.protocol import ReportArtifact, TaskSpec, new_id, utc_ts, write_json, ErrorInfo
from shared.resilience import AgentCallError
from shared.observability import StructuredLogger, correlation_id


class EventDrivenOrchestrator:
    STATES = ["NEW", "PLANNED", "EXECUTING", "REVIEWING", "DONE"]

    def __init__(self, workspace: Path, mode: str = "mock"):
        self.workspace = workspace
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.gateway = gateway_for_mode(mode=mode, cwd=workspace)
        self.mode = mode
        self.events: list[dict[str, Any]] = []
        self.logger = StructuredLogger("EventDrivenOrchestrator")

    def emit(self, task_id: str, state: str, detail: str) -> None:
        event = {"task_id": task_id, "state": state, "detail": detail, "created_at": utc_ts()}
        self.events.append(event)
        self.logger.log_event("state_transition", task_id=task_id, state=state, detail=detail)

    def run(self, task: TaskSpec) -> dict[str, Any]:
        task_id = new_id("evt")
        correlation_id.set(task_id)
        errors = []

        self.emit(task_id, "NEW", "task received")

        try:
            plan = self.gateway.create_plan(task_id, task)
            write_json(self.workspace / "plan.json", plan)
            self.emit(task_id, "PLANNED", "plan artifact saved")
        except AgentCallError as e:
            errors.append(ErrorInfo(error_type="plan_failed", message=str(e), attempt=e.attempt))
            self.emit(task_id, "PLANNED", f"plan failed: {str(e)}")
            plan = {"error": str(e)}
            write_json(self.workspace / "plan.json", plan)

        try:
            result = self.gateway.execute_plan(task_id, task, plan)
            write_json(self.workspace / "result.json", result)
            self.emit(task_id, "EXECUTING", "execution artifact saved")
        except AgentCallError as e:
            errors.append(ErrorInfo(error_type="execution_failed", message=str(e), attempt=e.attempt))
            self.emit(task_id, "EXECUTING", f"execution failed: {str(e)}")
            result = {"error": str(e)}
            write_json(self.workspace / "result.json", result)

        try:
            verdict = self.gateway.review_execution(task_id, task, plan, result)
            write_json(self.workspace / "verdict.json", verdict)
            self.emit(task_id, "REVIEWING", "review artifact saved")
        except AgentCallError as e:
            errors.append(ErrorInfo(error_type="review_failed", message=str(e), attempt=e.attempt))
            self.emit(task_id, "REVIEWING", f"review failed: {str(e)}")
            verdict = {"error": str(e), "approved": False}
            write_json(self.workspace / "verdict.json", verdict)

        report = ReportArtifact(
            task_id=task_id,
            created_at=utc_ts(),
            lifecycle=[event["state"] for event in self.events] + ["DONE"],
            summary=f"Event-driven flow finished in {self.mode} mode",
            files=result.get("changed_files", []),
            commands=result.get("commands_run", []),
            review_outcome="approved" if verdict.get("approved") else "rejected",
            errors=[asdict(e) for e in errors],
        )
        write_json(self.workspace / "events.json", {"events": self.events})
        write_json(self.workspace / "report.json", asdict(report))
        self.emit(task_id, "DONE", "report saved")
        write_json(self.workspace / "events.json", {"events": self.events})
        self.logger.log_event("orchestrator_complete", task_id=task_id, errors_count=len(errors))
        return {"report": asdict(report), "events": self.events}
