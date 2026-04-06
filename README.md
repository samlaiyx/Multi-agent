# Multi-agent

一个渐进式本地多 Agent 学习仓库，目标是把 **Codex + Claude Code 自动协作** 这件事拆成三套能直接在本地跑起来的方案。

## 目录
- `solutions/01_mvp_file_bus`：最小 MVP，文件总线 + 回合制。
- `solutions/02_event_driven`：进阶版，事件驱动 + 状态流转。
- `solutions/03_service_orchestrator`：高级版，本地 HTTP orchestration service。
- `shared/`：共享协议、prompt 生成器、mock/real agent gateway。
- `scripts/`：一键跑全部 demo / tests。
- `docs/prompts/`：你后续让 agent 改这个仓库时可直接复制的 prompt。

## 设计原则
- 每次改动都要讲清楚边界。
- 每次改动都要补测试或说明为何不补。
- 每次改动都要做回归验证。
- 每次改动都要做 review 总结。

## 快速开始
```bash
python scripts/run_all_tests.py
python scripts/run_all_demos.py
```

## 真实 CLI 接入
默认是 `mock` 模式，方便本地直接看效果。
如果你已经装好并能直接在终端执行：
- `claude -p`
- `codex exec`

则可切到真实模式：

```bash
export MULTI_AGENT_MODE=real
export CLAUDE_PLAN_CMD="claude -p"
export CLAUDE_REVIEW_CMD="claude -p"
export CODEX_EXEC_CMD="codex exec"
python solutions/01_mvp_file_bus/run_demo.py --mode real
```

## 推荐学习顺序
1. 先跑 `01_mvp_file_bus`，理解最小闭环。
2. 再看 `02_event_driven`，理解事件与状态机。
3. 最后看 `03_service_orchestrator`，理解如何把它服务化。
