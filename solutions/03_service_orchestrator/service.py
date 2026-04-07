from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from shared.agent_gateways import gateway_for_mode
from shared.protocol import ReportArtifact, TaskSpec, new_id, utc_ts, ErrorInfo
from shared.resilience import AgentCallError
from shared.observability import StructuredLogger, correlation_id


class OrchestratorService:
    def __init__(self, workspace: Path):
        self.workspace = workspace
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.jobs: dict[str, dict[str, Any]] = {}
        self.logger = StructuredLogger("OrchestratorService")

    def create_job(self, title: str, objective: str, mode: str = "mock") -> dict[str, Any]:
        job_id = new_id("svc")
        self.jobs[job_id] = {
            "job_id": job_id,
            "status": "NEW",
            "mode": mode,
            "title": title,
            "objective": objective,
            "artifacts": {},
            "errors": [],
        }
        self.logger.log_event("job_created", job_id=job_id, mode=mode)
        return self.jobs[job_id]

    def run_job(self, job_id: str) -> dict[str, Any]:
        job = self.jobs[job_id]
        correlation_id.set(job_id)
        errors = []

        gateway = gateway_for_mode(mode=job["mode"], cwd=self.workspace)
        task = TaskSpec(
            title=job["title"],
            objective=job["objective"],
            constraints=["tests required", "review required", "report required"],
            acceptance_criteria=["plan", "execution", "review", "report"],
        )

        job["status"] = "PLANNING"
        try:
            plan = gateway.create_plan(job_id, task)
            job["artifacts"]["plan"] = plan
        except AgentCallError as e:
            errors.append(ErrorInfo(error_type="plan_failed", message=str(e), attempt=e.attempt))
            self.logger.log_event("job_error", job_id=job_id, step="planning", error=str(e))
            plan = {"error": str(e)}
            job["artifacts"]["plan"] = plan

        job["status"] = "EXECUTING"
        try:
            result = gateway.execute_plan(job_id, task, plan)
            job["artifacts"]["result"] = result
        except AgentCallError as e:
            errors.append(ErrorInfo(error_type="execution_failed", message=str(e), attempt=e.attempt))
            self.logger.log_event("job_error", job_id=job_id, step="executing", error=str(e))
            result = {"error": str(e)}
            job["artifacts"]["result"] = result

        job["status"] = "REVIEWING"
        try:
            verdict = gateway.review_execution(job_id, task, plan, result)
            job["artifacts"]["verdict"] = verdict
        except AgentCallError as e:
            errors.append(ErrorInfo(error_type="review_failed", message=str(e), attempt=e.attempt))
            self.logger.log_event("job_error", job_id=job_id, step="reviewing", error=str(e))
            verdict = {"error": str(e), "approved": False}
            job["artifacts"]["verdict"] = verdict

        report = ReportArtifact(
            task_id=job_id,
            created_at=utc_ts(),
            lifecycle=["NEW", "PLANNING", "EXECUTING", "REVIEWING", "DONE"],
            summary="Local HTTP orchestrator flow finished",
            files=result.get("changed_files", []),
            commands=result.get("commands_run", []),
            review_outcome="approved" if verdict.get("approved") else "rejected",
            errors=[asdict(e) for e in errors],
        )
        job["artifacts"]["report"] = asdict(report)
        job["errors"] = [asdict(e) for e in errors]
        job["status"] = "DONE"
        self.logger.log_event("job_complete", job_id=job_id, errors_count=len(errors))
        return job

    def get_job(self, job_id: str) -> dict[str, Any]:
        return self.jobs[job_id]
