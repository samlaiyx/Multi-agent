# 03 Service Prompt

让 Agent 修改这一套方案时，建议直接给：

- 只允许修改 `solutions/03_service_orchestrator` 与必要的 `shared/` 文件。
- 保持本地 HTTP service orchestration 定位。
- 不要把复杂持久化和消息队列直接塞进来。
