# Solution 04: DAG Orchestrator

## Overview

The DAG (Directed Acyclic Graph) Orchestrator extends the multi-agent pattern to support dynamic dependency graphs with arbitrary agent topologies. Unlike solutions 01-03 which hardcode a 3-agent pipeline, this solution allows you to declaratively define agent dependencies and automatically computes execution order.

## Key Features

- **Declarative Dependencies**: Define agent relationships using `AgentGraph`
- **Topological Sorting**: Automatically compute correct execution order
- **Parallel Batch Detection**: Identify agents that can run concurrently
- **Cycle Detection**: Prevent invalid dependency graphs at construction time
- **Multiple Agent Roles**: PLANNER, EXECUTOR, REVIEWER, TESTER, DOCUMENTER

## Architecture

```
AgentGraph (dependency definition)
    ↓
Topological Sort (execution order)
    ↓
DagOrchestrator (sequential execution)
    ↓
Artifacts + Report
```

## Example Usage

```python
from shared.agent_graph import AgentGraph, AgentNode, AgentRole
from solutions.dag_orchestrator.dag_orchestrator import DagOrchestrator

# Define a 4-agent graph: plan -> exec -> [test, review]
graph = AgentGraph(nodes={
    "plan": AgentNode(id="plan", role=AgentRole.PLANNER, depends_on=[]),
    "exec": AgentNode(id="exec", role=AgentRole.EXECUTOR, depends_on=["plan"]),
    "test": AgentNode(id="test", role=AgentRole.TESTER, depends_on=["exec"]),
    "review": AgentNode(id="review", role=AgentRole.REVIEWER, depends_on=["exec", "test"]),
})

orchestrator = DagOrchestrator(workspace=Path("runtime"), graph=graph, mode="mock")
result = orchestrator.run(task)
```

## Differences from Solutions 01-03

| Feature | Solutions 01-03 | Solution 04 |
|---------|----------------|-------------|
| Agent Count | Fixed (3) | Dynamic (any) |
| Dependencies | Hardcoded | Declarative |
| Execution Order | Linear | Topological |
| Parallel Detection | No | Yes |
| Extensibility | Low | High |

## Parallel Batches

The `get_parallel_batches()` method groups agents by depth in the dependency graph:

```python
batches = graph.get_parallel_batches()
# Example output: [["plan"], ["exec"], ["test"], ["review"]]
# Agents in the same batch can run concurrently (future enhancement)
```

**Note**: Current implementation executes agents sequentially. Solution 05 adds true parallel execution using asyncio.

## Error Handling

Like solutions 01-03, this solution includes:
- Retry logic with exponential backoff
- Timeout control (300s default)
- Structured logging with correlation IDs
- Error tracking in final report

## Testing

Run tests:
```bash
python solutions/04_dag_orchestrator/tests/test_dag.py
```

Run demo:
```bash
python solutions/04_dag_orchestrator/run_demo.py
```

## When to Use

- **Use Solution 04** when you need more than 3 agents or complex dependencies
- **Use Solutions 01-03** for simple linear workflows (easier to understand)
- **Use Solution 05** when you need true parallel execution (coming next)

## Limitations

- Executes agents sequentially (no true parallelism yet)
- All agents must use the same gateway mode (mock or real)
- No conditional execution (all agents always run)
- No dynamic graph modification during execution

## Next Steps

Solution 05 will add:
- Async/await for true parallel execution
- SQLite persistence for state recovery
- Task cancellation support
- HTTP service wrapper
