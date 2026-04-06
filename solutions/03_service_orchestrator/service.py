from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from shared.agent_gateways import gateway_for_mode
from shared.protocol import ReportArtifact, TaskSpec, new_id, utc_ts


class OrchestratorService:
    def __init__(self, workspace: Path):
        self.workspace = workspace
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.jobs: dict[str, dict[str, Any]] = {}

    def create_job(self, title: str, objective: str, mode: str = "mock") -> dict[str, Any]:
        job_id = new_id("svc")
        self.jobs[job_id] = {
            "job_id": job_id,
            "status": "NEW",
            "mode": mode,
            "title": title,
            "objective": objective,
            "artifacts": {},
        }
        return self.jobs[job_id]

    def run_job(self, job_id: str) -> dict[str, Any]:
        job = self.jobs[job_id]
        gateway = gateway_for_mode(mode=job["mode"], cwd=self.workspace)
        task = TaskSpec(
            title=job["title"],
            objective=job["objective"],
            constraints=["tests required", "review required", "report required"],
            acceptance_criteria=["plan", "execution", "review", "report"],
        )
        job["status"] = "PLANNING"
        plan = gateway.create_plan(job_id, task)
        job["artifacts"]["plan"] = plan

        job["status"] = "EXECUTING"
        result = gateway.execute_plan(job_id, task, plan)
        job["artifacts"]["result"] = result

        job["status"] = "REVIEWING"
        verdict = gateway.review_execution(job_id, task, plan, result)
        job["artifacts"]["verdict"] = verdict

        report = ReportArtifact(
            task_id=job_id,
            created_at=utc_ts(),
            lifecycle=["NEW", "PLANNING", "EXECUTING", "REVIEWING", "DONE"],
            summary="Local HTTP orchestrator flow finished",
            files=result.get("changed_files", []),
            commands=result.get("commands_run", []),
            review_outcome="approved" if verdict.get("approved") else "rejected",
        )
        job["artifacts"]["report"] = asdict(report)
        job["status"] = "DONE"
        return job

    def get_job(self, job_id: str) -> dict[str, Any]:
        return self.jobs[job_id]
