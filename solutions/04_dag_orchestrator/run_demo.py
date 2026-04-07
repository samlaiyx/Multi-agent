from __future__ import annotations

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.agent_graph import AgentGraph, AgentNode, AgentRole
from shared.protocol import TaskSpec

# Add current solution directory to path
sys.path.insert(0, str(Path(__file__).parent))
from dag_orchestrator import DagOrchestrator


def main():
    # Define a 4-agent DAG: plan -> exec -> [test, review]
    # Both test and review depend on exec
    graph = AgentGraph(
        nodes={
            "plan": AgentNode(id="plan", role=AgentRole.PLANNER, depends_on=[]),
            "exec": AgentNode(id="exec", role=AgentRole.EXECUTOR, depends_on=["plan"]),
            "test": AgentNode(id="test", role=AgentRole.TESTER, depends_on=["exec"]),
            "review": AgentNode(id="review", role=AgentRole.REVIEWER, depends_on=["exec", "test"]),
        }
    )

    workspace = Path(__file__).parent / "runtime"
    orchestrator = DagOrchestrator(workspace=workspace, graph=graph, mode="mock")

    task = TaskSpec(
        title="demo-dag",
        objective="Demonstrate DAG orchestration with 4 agents: plan -> exec -> test -> review",
        constraints=["follow DAG dependencies", "tests required", "review required"],
        acceptance_criteria=["plan created", "execution completed", "tests passed", "review approved"],
    )

    print("[04 DAG] running...")
    result = orchestrator.run(task)

    print("[04 DAG] done")
    print(f"Execution order: {result['execution_order']}")
    print(f"Report: {result['report']}")


if __name__ == "__main__":
    main()
