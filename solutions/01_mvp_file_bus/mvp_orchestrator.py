from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from shared.agent_gateways import gateway_for_mode
from shared.protocol import ReportArtifact, TaskSpec, new_id, read_json, utc_ts, write_json, ErrorInfo
from shared.resilience import AgentCallError
from shared.observability import StructuredLogger, correlation_id


class FileBusOrchestrator:
    def __init__(self, workspace: Path, mode: str = "mock"):
        self.workspace = workspace
        self.mode = mode
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.gateway = gateway_for_mode(mode=mode, cwd=workspace)
        self.logger = StructuredLogger("FileBusOrchestrator")

    def run(self, task: TaskSpec) -> dict[str, Any]:
        task_id = new_id("mvp")
        correlation_id.set(task_id)

        task_path = self.workspace / "task.json"
        plan_path = self.workspace / "plan.json"
        result_path = self.workspace / "result.json"
        verdict_path = self.workspace / "verdict.json"
        report_path = self.workspace / "report.json"

        errors = []
        lifecycle = []

        write_json(task_path, {"task_id": task_id, **asdict(task)})
        lifecycle.append("task_saved")

        try:
            self.logger.log_event("orchestrator_step", step="create_plan", task_id=task_id)
            plan = self.gateway.create_plan(task_id=task_id, task=task)
            write_json(plan_path, plan)
            lifecycle.append("plan_created")
        except AgentCallError as e:
            errors.append(ErrorInfo(error_type="plan_failed", message=str(e), attempt=e.attempt))
            self.logger.log_event("orchestrator_error", step="create_plan", error=str(e))
            plan = {"error": str(e)}
            write_json(plan_path, plan)

        try:
            self.logger.log_event("orchestrator_step", step="execute_plan", task_id=task_id)
            result = self.gateway.execute_plan(task_id=task_id, task=task, plan=plan)
            write_json(result_path, result)
            lifecycle.append("execution_finished")
        except AgentCallError as e:
            errors.append(ErrorInfo(error_type="execution_failed", message=str(e), attempt=e.attempt))
            self.logger.log_event("orchestrator_error", step="execute_plan", error=str(e))
            result = {"error": str(e)}
            write_json(result_path, result)

        try:
            self.logger.log_event("orchestrator_step", step="review_execution", task_id=task_id)
            verdict = self.gateway.review_execution(task_id=task_id, task=task, plan=plan, execution=result)
            write_json(verdict_path, verdict)
            lifecycle.append("review_finished")
        except AgentCallError as e:
            errors.append(ErrorInfo(error_type="review_failed", message=str(e), attempt=e.attempt))
            self.logger.log_event("orchestrator_error", step="review_execution", error=str(e))
            verdict = {"error": str(e), "approved": False}
            write_json(verdict_path, verdict)

        report = ReportArtifact(
            task_id=task_id,
            created_at=utc_ts(),
            lifecycle=lifecycle,
            summary=f"MVP flow finished in {self.mode} mode",
            files=result.get("changed_files", []),
            commands=result.get("commands_run", []),
            review_outcome="approved" if verdict.get("approved") else "rejected",
            errors=[asdict(e) for e in errors],
        )
        write_json(report_path, asdict(report))
        self.logger.log_event("orchestrator_complete", task_id=task_id, errors_count=len(errors))
        return read_json(report_path)
