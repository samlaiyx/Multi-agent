# 01 MVP Prompt

让 Agent 修改这一套方案时，建议直接给：

- 只允许修改 `solutions/01_mvp_file_bus` 与必要的 `shared/` 文件。
- 保持文件总线 + 回合制，不要引入 event bus 或 http service。
- 所有行为变更都要补测试并运行 `python scripts/run_all_tests.py`。
