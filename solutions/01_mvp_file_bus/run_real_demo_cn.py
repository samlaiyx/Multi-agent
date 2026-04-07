"""
真实协作演示（中文版）：让 Claude + Codex 协作完成数据分析任务
"""
from pathlib import Path
from shared.protocol import TaskSpec
from mvp_orchestrator import FileBusOrchestrator


def main():
    # 使用项目根目录作为工作空间
    project_root = Path(__file__).resolve().parents[2]
    workspace = project_root / "runtime_real_demo"

    task = TaskSpec(
        title="添加数据分析工具",
        objective="在 shared/ 目录下创建一个 data_analyzer.py 文件，提供基础的数据统计分析功能",
        constraints=[
            "使用 Python 标准库，不依赖第三方包",
            "提供至少3个分析函数：均值、中位数、标准差",
            "每个函数都要有文档字符串说明",
            "代码总行数控制在 80 行以内",
            "遵循项目现有代码风格"
        ],
        acceptance_criteria=[
            "data_analyzer.py 文件在 shared/ 目录下创建成功",
            "包含 calculate_mean、calculate_median、calculate_std 三个函数",
            "每个函数都有清晰的文档字符串",
            "代码能通过 python -m py_compile 语法检查",
            "函数能正确处理空列表等边界情况"
        ]
    )

    print("="*60)
    print("真实 Claude + Codex 协作演示（中文版）")
    print("="*60)
    print(f"\n任务：{task.title}")
    print(f"目标：{task.objective}")
    print(f"工作空间：{workspace}")
    print("\n这将需要几分钟时间...")
    print("已启用调试模式，可查看详细日志\n")

    # 使用 real 模式
    orchestrator = FileBusOrchestrator(
        workspace=workspace,
        mode="real"
    )

    result = orchestrator.run(task)

    print("\n" + "="*60)
    print("协作完成")
    print("="*60)
    print(f"\n任务 ID：{result['task_id']}")
    print(f"生命周期：{' -> '.join(result['lifecycle'])}")
    print(f"审查结果：{result['review_outcome']}")
    print(f"\n变更文件：{result['files']}")
    print(f"执行命令：{len(result['commands'])} 个")

    if result['errors']:
        print(f"\n遇到错误：{len(result['errors'])} 个")
        for err in result['errors']:
            print(f"  - {err['error_type']}: {err['message']}")
    else:
        print("\n无错误")

    print(f"\n生成的文件保存在：{workspace}")
    print("  - task.json          输入任务")
    print("  - plan.json          Claude 规划")
    print("  - result.json        Codex 执行结果")
    print("  - verdict.json       Claude 审查")
    print("  - report.json        最终报告")
    print("  - .prompt_*.txt      原始 Prompt（调试模式）")

    return 0 if result['review_outcome'] == 'approved' else 1


if __name__ == "__main__":
    raise SystemExit(main())
