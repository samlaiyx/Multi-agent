from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from shared.agent_graph import AgentGraph, AgentNode, AgentRole


class TestAgentGraph(unittest.TestCase):
    def test_simple_linear_graph(self):
        graph = AgentGraph(
            nodes={
                "a": AgentNode(id="a", role=AgentRole.PLANNER, depends_on=[]),
                "b": AgentNode(id="b", role=AgentRole.EXECUTOR, depends_on=["a"]),
                "c": AgentNode(id="c", role=AgentRole.REVIEWER, depends_on=["b"]),
            }
        )

        order = graph.topological_sort()
        self.assertEqual(order, ["a", "b", "c"])

    def test_parallel_branches(self):
        graph = AgentGraph(
            nodes={
                "a": AgentNode(id="a", role=AgentRole.PLANNER, depends_on=[]),
                "b": AgentNode(id="b", role=AgentRole.EXECUTOR, depends_on=["a"]),
                "c": AgentNode(id="c", role=AgentRole.TESTER, depends_on=["a"]),
                "d": AgentNode(id="d", role=AgentRole.REVIEWER, depends_on=["b", "c"]),
            }
        )

        order = graph.topological_sort()
        # a must be first, d must be last, b and c can be in any order
        self.assertEqual(order[0], "a")
        self.assertEqual(order[-1], "d")
        self.assertIn("b", order)
        self.assertIn("c", order)

    def test_parallel_batches(self):
        graph = AgentGraph(
            nodes={
                "a": AgentNode(id="a", role=AgentRole.PLANNER, depends_on=[]),
                "b": AgentNode(id="b", role=AgentRole.EXECUTOR, depends_on=["a"]),
                "c": AgentNode(id="c", role=AgentRole.TESTER, depends_on=["a"]),
                "d": AgentNode(id="d", role=AgentRole.REVIEWER, depends_on=["b", "c"]),
            }
        )

        batches = graph.get_parallel_batches()
        self.assertEqual(len(batches), 3)
        self.assertEqual(batches[0], ["a"])
        self.assertCountEqual(batches[1], ["b", "c"])  # Order doesn't matter
        self.assertEqual(batches[2], ["d"])

    def test_cycle_detection(self):
        with self.assertRaises(ValueError) as ctx:
            AgentGraph(
                nodes={
                    "a": AgentNode(id="a", role=AgentRole.PLANNER, depends_on=["b"]),
                    "b": AgentNode(id="b", role=AgentRole.EXECUTOR, depends_on=["a"]),
                }
            )
        self.assertIn("cycle", str(ctx.exception).lower())

    def test_self_cycle_detection(self):
        with self.assertRaises(ValueError) as ctx:
            AgentGraph(
                nodes={
                    "a": AgentNode(id="a", role=AgentRole.PLANNER, depends_on=["a"]),
                }
            )
        self.assertIn("cycle", str(ctx.exception).lower())

    def test_invalid_dependency(self):
        with self.assertRaises(ValueError) as ctx:
            AgentGraph(
                nodes={
                    "a": AgentNode(id="a", role=AgentRole.PLANNER, depends_on=["nonexistent"]),
                }
            )
        self.assertIn("non-existent", str(ctx.exception).lower())

    def test_complex_dag(self):
        graph = AgentGraph(
            nodes={
                "plan": AgentNode(id="plan", role=AgentRole.PLANNER, depends_on=[]),
                "exec1": AgentNode(id="exec1", role=AgentRole.EXECUTOR, depends_on=["plan"]),
                "exec2": AgentNode(id="exec2", role=AgentRole.EXECUTOR, depends_on=["plan"]),
                "test1": AgentNode(id="test1", role=AgentRole.TESTER, depends_on=["exec1"]),
                "test2": AgentNode(id="test2", role=AgentRole.TESTER, depends_on=["exec2"]),
                "review": AgentNode(id="review", role=AgentRole.REVIEWER, depends_on=["test1", "test2"]),
            }
        )

        batches = graph.get_parallel_batches()
        self.assertEqual(len(batches), 4)
        self.assertEqual(batches[0], ["plan"])
        self.assertCountEqual(batches[1], ["exec1", "exec2"])
        self.assertCountEqual(batches[2], ["test1", "test2"])
        self.assertEqual(batches[3], ["review"])


class TestDagOrchestrator(unittest.TestCase):
    def test_dag_orchestrator_execution(self):
        from tempfile import TemporaryDirectory
        from shared.protocol import TaskSpec

        # Import with correct path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from dag_orchestrator import DagOrchestrator

        graph = AgentGraph(
            nodes={
                "plan": AgentNode(id="plan", role=AgentRole.PLANNER, depends_on=[]),
                "exec": AgentNode(id="exec", role=AgentRole.EXECUTOR, depends_on=["plan"]),
                "review": AgentNode(id="review", role=AgentRole.REVIEWER, depends_on=["exec"]),
            }
        )

        with TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            orchestrator = DagOrchestrator(workspace=workspace, graph=graph, mode="mock")

            task = TaskSpec(
                title="test-dag",
                objective="Test DAG orchestration",
                constraints=["test constraint"],
                acceptance_criteria=["test criteria"],
            )

            result = orchestrator.run(task)

            self.assertIn("report", result)
            self.assertIn("results", result)
            self.assertIn("execution_order", result)
            self.assertEqual(result["execution_order"], ["plan", "exec", "review"])
            self.assertEqual(len(result["results"]), 3)

            # Verify artifacts were written
            self.assertTrue((workspace / "plan.json").exists())
            self.assertTrue((workspace / "exec.json").exists())
            self.assertTrue((workspace / "review.json").exists())
            self.assertTrue((workspace / "report.json").exists())


if __name__ == "__main__":
    unittest.main()
