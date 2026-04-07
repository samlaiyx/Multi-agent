from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from shared.agent_gateways import gateway_for_mode
from shared.agent_graph import AgentGraph, AgentRole
from shared.protocol import ReportArtifact, TaskSpec, new_id, utc_ts, write_json, ErrorInfo
from shared.resilience import AgentCallError
from shared.observability import StructuredLogger, correlation_id


class DagOrchestrator:
    """Orchestrator that executes agents based on a dependency graph"""

    def __init__(self, workspace: Path, graph: AgentGraph, mode: str = "mock"):
        self.workspace = workspace
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.graph = graph
        self.mode = mode
        self.gateway = gateway_for_mode(mode=mode, cwd=workspace)
        self.logger = StructuredLogger("DagOrchestrator")

    def run(self, task: TaskSpec) -> dict[str, Any]:
        task_id = new_id("dag")
        correlation_id.set(task_id)

        self.logger.log_event("dag_execution_start", task_id=task_id, node_count=len(self.graph.nodes))

        # Get execution order
        execution_order = self.graph.topological_sort()
        batches = self.graph.get_parallel_batches()

        self.logger.log_event(
            "dag_execution_plan",
            task_id=task_id,
            execution_order=execution_order,
            batch_count=len(batches),
        )

        # Store results from each agent
        results: dict[str, dict[str, Any]] = {}
        errors = []
        lifecycle = []

        # Execute agents in topological order
        for node_id in execution_order:
            node = self.graph.nodes[node_id]
            self.logger.log_event("dag_node_start", task_id=task_id, node_id=node_id, role=node.role.value)

            try:
                # Execute agent based on role
                if node.role == AgentRole.PLANNER:
                    result = self.gateway.create_plan(task_id=task_id, task=task)
                    lifecycle.append(f"{node_id}_planned")
                elif node.role == AgentRole.EXECUTOR:
                    # Get plan from dependencies
                    plan = self._get_dependency_result(results, node.depends_on, "plan")
                    result = self.gateway.execute_plan(task_id=task_id, task=task, plan=plan)
                    lifecycle.append(f"{node_id}_executed")
                elif node.role == AgentRole.REVIEWER:
                    # Get plan and execution results from dependencies
                    plan = self._get_dependency_result(results, node.depends_on, "plan")
                    execution = self._get_dependency_result(results, node.depends_on, "execution")
                    result = self.gateway.review_execution(task_id=task_id, task=task, plan=plan, execution=execution)
                    lifecycle.append(f"{node_id}_reviewed")
                elif node.role == AgentRole.TESTER:
                    # For now, tester uses executor logic (can be extended)
                    plan = self._get_dependency_result(results, node.depends_on, "plan")
                    result = self.gateway.execute_plan(task_id=task_id, task=task, plan=plan)
                    lifecycle.append(f"{node_id}_tested")
                else:
                    # Default: treat as executor
                    plan = self._get_dependency_result(results, node.depends_on, "plan")
                    result = self.gateway.execute_plan(task_id=task_id, task=task, plan=plan)
                    lifecycle.append(f"{node_id}_completed")

                results[node_id] = result
                write_json(self.workspace / f"{node_id}.json", result)
                self.logger.log_event("dag_node_success", task_id=task_id, node_id=node_id)

            except AgentCallError as e:
                errors.append(ErrorInfo(error_type=f"{node_id}_failed", message=str(e), attempt=e.attempt))
                self.logger.log_event("dag_node_error", task_id=task_id, node_id=node_id, error=str(e))
                results[node_id] = {"error": str(e)}
                write_json(self.workspace / f"{node_id}.json", results[node_id])
                lifecycle.append(f"{node_id}_failed")

        # Generate report
        report = self._generate_report(task_id, results, lifecycle, errors)
        write_json(self.workspace / "report.json", asdict(report))

        self.logger.log_event("dag_execution_complete", task_id=task_id, errors_count=len(errors))

        return {"report": asdict(report), "results": results, "execution_order": execution_order}

    def _get_dependency_result(self, results: dict[str, dict[str, Any]], dependencies: list[str], result_type: str) -> dict[str, Any]:
        """
        Extract result from dependencies based on type.

        Args:
            results: All agent results so far
            dependencies: List of dependency node IDs
            result_type: Type of result to extract ("plan", "execution", etc.)

        Returns:
            The first matching result, or empty dict if not found
        """
        for dep_id in dependencies:
            if dep_id in results:
                dep_node = self.graph.nodes[dep_id]
                if result_type == "plan" and dep_node.role == AgentRole.PLANNER:
                    return results[dep_id]
                elif result_type == "execution" and dep_node.role in (AgentRole.EXECUTOR, AgentRole.TESTER):
                    return results[dep_id]

        # If no specific match, return first dependency result
        if dependencies and dependencies[0] in results:
            return results[dependencies[0]]

        return {}

    def _generate_report(
        self, task_id: str, results: dict[str, dict[str, Any]], lifecycle: list[str], errors: list[ErrorInfo]
    ) -> ReportArtifact:
        """Generate final report from all agent results"""
        # Collect files and commands from all executor/tester nodes
        all_files = []
        all_commands = []

        for node_id, result in results.items():
            node = self.graph.nodes[node_id]
            if node.role in (AgentRole.EXECUTOR, AgentRole.TESTER):
                all_files.extend(result.get("changed_files", []))
                all_commands.extend(result.get("commands_run", []))

        # Determine review outcome
        review_outcome = "not_reviewed"
        for node_id, result in results.items():
            node = self.graph.nodes[node_id]
            if node.role == AgentRole.REVIEWER:
                review_outcome = "approved" if result.get("approved") else "rejected"
                break

        return ReportArtifact(
            task_id=task_id,
            created_at=utc_ts(),
            lifecycle=lifecycle,
            summary=f"DAG orchestration finished in {self.mode} mode with {len(self.graph.nodes)} agents",
            files=all_files,
            commands=all_commands,
            review_outcome=review_outcome,
            errors=[asdict(e) for e in errors],
        )
