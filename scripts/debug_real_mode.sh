#!/bin/bash
# 调试 Real 模式的辅助脚本

export MULTI_AGENT_DEBUG=1
export MULTI_AGENT_MODE=real
export CLAUDE_PLAN_CMD="claude -p"
export CLAUDE_REVIEW_CMD="claude -p"
export CODEX_EXEC_CMD="codex exec"

echo "=== Multi-agent Real Mode Debug ==="
echo "Claude CLI: $(which claude)"
echo "Codex CLI: $(which codex)"
echo "Debug mode: ON"
echo ""

# 测试 CLI 可用性
echo "Testing Claude CLI..."
claude --version

echo ""
echo "Testing Codex CLI..."
codex --version

echo ""
echo "Running real demo..."
cd "$(dirname "$0")/.."
python solutions/01_mvp_file_bus/run_real_demo.py
