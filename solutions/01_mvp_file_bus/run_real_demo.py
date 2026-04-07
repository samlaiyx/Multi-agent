"""
真实协作演示：让 Claude + Codex 协作添加 CLI 入口
"""
from pathlib import Path
from shared.protocol import TaskSpec
from mvp_orchestrator import FileBusOrchestrator


def main():
    # 使用项目根目录作为工作空间
    project_root = Path(__file__).resolve().parents[2]
    workspace = project_root / "runtime_real_demo"

    task = TaskSpec(
        title="Add CLI entry point",
        objective="Create a cli.py file that provides a command-line interface for running different solutions",
        constraints=[
            "Use argparse for CLI parsing",
            "Support --solution and --mode arguments",
            "Add --help documentation",
            "Keep code under 100 lines",
            "Follow existing code style"
        ],
        acceptance_criteria=[
            "cli.py file created in project root",
            "Can run: python cli.py --solution 01 --mode mock",
            "Help text is clear and complete",
            "Code passes basic syntax check"
        ]
    )

    print("="*60)
    print("REAL CLAUDE + CODEX COLLABORATION DEMO")
    print("="*60)
    print(f"\nTask: {task.title}")
    print(f"Objective: {task.objective}")
    print(f"Workspace: {workspace}")
    print("\nThis will take a few minutes...")
    print("Set MULTI_AGENT_DEBUG=1 to see detailed logs\n")

    # 使用 real 模式
    orchestrator = FileBusOrchestrator(
        workspace=workspace,
        mode="real"
    )

    result = orchestrator.run(task)

    print("\n" + "="*60)
    print("COLLABORATION COMPLETE")
    print("="*60)
    print(f"\nTask ID: {result['task_id']}")
    print(f"Lifecycle: {' -> '.join(result['lifecycle'])}")
    print(f"Review: {result['review_outcome']}")
    print(f"\nFiles changed: {result['files']}")
    print(f"Commands run: {result['commands']}")

    if result['errors']:
        print(f"\nErrors encountered: {len(result['errors'])}")
        for err in result['errors']:
            print(f"  - {err['error_type']}: {err['message']}")
    else:
        print("\nNo errors")

    print(f"\nArtifacts saved to: {workspace}")
    print("  - task.json")
    print("  - plan.json")
    print("  - result.json")
    print("  - verdict.json")
    print("  - report.json")

    return 0 if result['review_outcome'] == 'approved' else 1


if __name__ == "__main__":
    raise SystemExit(main())
