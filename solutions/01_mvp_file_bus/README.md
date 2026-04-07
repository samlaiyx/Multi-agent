# 01 MVP File Bus

最简单版本。

## 思路
- Supervisor 写入 task artifact
- Claude 先出 plan
- Codex 按 plan 执行
- Claude 再做 review
- 最终产出 report

## 运行

### Mock 模式（默认）
```bash
python solutions/01_mvp_file_bus/run_demo.py
```

### Real 模式

#### 前置条件
- 已安装 Claude Code CLI (`claude`)
- 已安装 Codex CLI (`codex`)
- 两个 CLI 都在 PATH 中

验证安装：
```bash
claude --version
codex --version
```

#### 运行真实协作演示

```bash
# 设置环境变量
export MULTI_AGENT_MODE=real
export CLAUDE_PLAN_CMD="claude -p"
export CLAUDE_REVIEW_CMD="claude -p"
export CODEX_EXEC_CMD="codex exec"

# 运行演示
python solutions/01_mvp_file_bus/run_real_demo.py
```

#### 调试模式

```bash
export MULTI_AGENT_DEBUG=1
python solutions/01_mvp_file_bus/run_real_demo.py
```

调试模式会：
- 打印完整的 prompt 内容
- 打印 CLI 的原始输出
- 打印 JSON 解析结果
- 保留临时 prompt 文件

#### 预期结果

成功运行后，会在 `runtime_real_demo/` 目录生成：
- `task.json` - 输入任务
- `plan.json` - Claude 生成的计划
- `result.json` - Codex 执行结果
- `verdict.json` - Claude 审查结果
- `report.json` - 最终报告

#### 故障排查

**问题：JSON 解析失败**
- 检查 CLI 输出格式
- 启用 MULTI_AGENT_DEBUG=1 查看原始输出
- 检查 prompt 是否清晰

**问题：CLI 调用超时**
- 默认超时 300 秒
- 可通过修改 `shared/resilience.py` 中的 RetryConfig 调整

**问题：CLI 返回错误**
- 检查 CLI 是否正确安装
- 检查环境变量是否正确设置
- 查看 stderr 日志

## 目录关注点
- `mvp_orchestrator.py`
- `run_demo.py`
- `run_real_demo.py` - 真实协作演示
- `tests/test_mvp.py`
- `runtime/`
