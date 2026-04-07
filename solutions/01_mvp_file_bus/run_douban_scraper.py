"""
真实协作演示：让 Claude + Codex 协作抓取豆瓣电影 Top 100
"""
from pathlib import Path
from shared.protocol import TaskSpec
from mvp_orchestrator import FileBusOrchestrator


def main():
    project_root = Path(__file__).resolve().parents[2]
    workspace = project_root / "runtime_douban_scraper"

    task = TaskSpec(
        title="抓取豆瓣电影 Top 100",
        objective="在 shared/ 目录下创建 douban_scraper.py，抓取豆瓣电影 Top 250 的前 100 部电影数据并输出 JSON",
        constraints=[
            "仅使用 Python 标准库（urllib.request, html.parser, json, time, dataclasses）",
            "设置真实的 User-Agent 请求头",
            "页面请求间隔 2-3 秒，避免被封禁",
            "处理分页：每页 25 部电影，共需 4 页",
            "提取 10 个字段：rank, title, title_en, rating, rating_count, year, director, actors, genres, quote, url",
            "输出 JSON 格式，包含 metadata（抓取时间、来源、总数）和 movies 数组",
            "代码总行数控制在 300 行以内",
            "添加完整的文档字符串和类型注解（使用 from __future__ import annotations）",
            "使用 dataclass 定义 Movie 数据结构",
            "处理 HTTP 错误和解析异常"
        ],
        acceptance_criteria=[
            "douban_scraper.py 文件在 shared/ 目录下创建成功",
            "包含 Movie dataclass、DoubanMovieParser(HTMLParser)、DoubanScraper 三个核心组件",
            "能成功抓取至少 100 部电影数据",
            "每部电影包含所有 10 个必需字段",
            "输出 JSON 文件格式正确，包含 metadata 和 movies 两个顶层键",
            "代码通过 python -m py_compile shared/douban_scraper.py 语法检查",
            "处理网络错误（try-except）和空数据情况",
            "请求间隔至少 2 秒（使用 time.sleep）",
            "中文字符正确编码（UTF-8）"
        ]
    )

    print("=" * 60)
    print("真实 Claude + Codex 协作演示：豆瓣电影 Top 100 抓取")
    print("=" * 60)
    print(f"\n任务：{task.title}")
    print(f"目标：{task.objective}")
    print(f"工作空间：{workspace}")
    print("\n这将需要 10-15 分钟...")
    print("已启用调试模式，可查看详细日志\n")

    # 使用 real 模式
    orchestrator = FileBusOrchestrator(
        workspace=workspace,
        mode="real"
    )

    result = orchestrator.run(task)

    print("\n" + "=" * 60)
    print("协作完成")
    print("=" * 60)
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
    print("  - shared/douban_scraper.py  生成的爬虫代码")

    return 0 if result['review_outcome'] == 'approved' else 1


if __name__ == "__main__":
    raise SystemExit(main())
