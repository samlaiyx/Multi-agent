# Step by Step 落地说明

## 1. 先跑测试
```bash
python scripts/run_all_tests.py
```

## 2. 再跑三套 Demo
```bash
python scripts/run_all_demos.py
```

## 3. 先看 01 MVP
看它如何把：task -> plan -> execution -> review -> report
落成一组 JSON artifact。

## 4. 再看 02 Event Driven
看它如何在同样闭环上加入事件流和状态记录。

## 5. 最后看 03 Service Orchestrator
看它如何把 supervisor 封装成可调用服务。

## 6. 接真实 CLI
把 `shared/agent_gateways.py` 里的 real gateway 接上你本地可用的 `claude` / `codex` 命令。

## 7. 后续扩展
- 加入 git diff 审核
- 加入测试失败重试
- 加入 hook / webhook
- 加入持久化任务存储
