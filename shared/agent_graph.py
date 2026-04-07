from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AgentRole(Enum):
    """Roles that agents can play in the orchestration"""

    PLANNER = "planner"
    EXECUTOR = "executor"
    REVIEWER = "reviewer"
    TESTER = "tester"
    DOCUMENTER = "documenter"


@dataclass
class AgentNode:
    """Represents a single agent in the dependency graph"""

    id: str
    role: AgentRole
    depends_on: list[str] = field(default_factory=list)


@dataclass
class AgentGraph:
    """Directed acyclic graph of agent dependencies"""

    nodes: dict[str, AgentNode]

    def __post_init__(self):
        """Validate graph on construction"""
        self._validate_dependencies()
        cycles = self.detect_cycles()
        if cycles:
            raise ValueError(f"Graph contains cycles: {cycles}")

    def _validate_dependencies(self) -> None:
        """Ensure all dependencies reference existing nodes"""
        for node_id, node in self.nodes.items():
            for dep_id in node.depends_on:
                if dep_id not in self.nodes:
                    raise ValueError(f"Node '{node_id}' depends on non-existent node '{dep_id}'")

    def detect_cycles(self) -> list[list[str]]:
        """
        Detect cycles in the graph using DFS.

        Returns:
            List of cycles found (each cycle is a list of node IDs)
        """
        cycles = []
        visited = set()
        rec_stack = set()

        def visit(node_id: str, path: list[str]) -> None:
            if node_id in rec_stack:
                # Found a cycle
                cycle_start = path.index(node_id)
                cycles.append(path[cycle_start:] + [node_id])
                return

            if node_id in visited:
                return

            visited.add(node_id)
            rec_stack.add(node_id)

            for dep_id in self.nodes[node_id].depends_on:
                visit(dep_id, path + [node_id])

            rec_stack.remove(node_id)

        for node_id in self.nodes:
            if node_id not in visited:
                visit(node_id, [])

        return cycles

    def topological_sort(self) -> list[str]:
        """
        Return nodes in topological order (dependencies before dependents).

        Returns:
            List of node IDs in execution order

        Raises:
            ValueError: If graph contains cycles
        """
        visited = set()
        order = []

        def visit(node_id: str) -> None:
            if node_id in visited:
                return
            visited.add(node_id)

            # Visit all dependencies first
            for dep_id in self.nodes[node_id].depends_on:
                visit(dep_id)

            order.append(node_id)

        for node_id in self.nodes:
            visit(node_id)

        return order

    def get_parallel_batches(self) -> list[list[str]]:
        """
        Group nodes into batches that can run in parallel.

        Nodes in the same batch have no dependencies on each other.
        Batches are ordered such that all dependencies of a batch
        are in earlier batches.

        Returns:
            List of batches, where each batch is a list of node IDs
        """
        # Calculate depth of each node (max distance from root)
        depths: dict[str, int] = {}

        def calculate_depth(node_id: str) -> int:
            if node_id in depths:
                return depths[node_id]

            node = self.nodes[node_id]
            if not node.depends_on:
                depths[node_id] = 0
                return 0

            max_dep_depth = max(calculate_depth(dep_id) for dep_id in node.depends_on)
            depths[node_id] = max_dep_depth + 1
            return depths[node_id]

        for node_id in self.nodes:
            calculate_depth(node_id)

        # Group nodes by depth
        max_depth = max(depths.values()) if depths else 0
        batches = [[] for _ in range(max_depth + 1)]

        for node_id, depth in depths.items():
            batches[depth].append(node_id)

        return batches
