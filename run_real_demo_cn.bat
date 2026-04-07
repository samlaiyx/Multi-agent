@echo off
chcp 65001 >nul
echo ============================================================
echo Multi-agent 真实协作演示（中文版）
echo ============================================================
echo.

REM 设置环境变量
set MULTI_AGENT_MODE=real
set MULTI_AGENT_DEBUG=1
set CLAUDE_PLAN_CMD=claude -p
set CLAUDE_REVIEW_CMD=claude -p
set CODEX_EXEC_CMD=codex exec
set PYTHONPATH=%~dp0

echo [环境配置]
echo - 模式: %MULTI_AGENT_MODE%
echo - 调试: %MULTI_AGENT_DEBUG%
echo - Claude CLI: %CLAUDE_PLAN_CMD%
echo - Codex CLI: %CODEX_EXEC_CMD%
echo.

echo [CLI 版本检查]
claude --version
codex --version
echo.

echo [开始运行真实协作演示]
echo 任务：添加一个数据分析工具
echo 预计耗时：3-5 分钟
echo.

python solutions\01_mvp_file_bus\run_real_demo_cn.py

echo.
echo ============================================================
echo 演示完成！
echo ============================================================
echo.
echo 查看生成的文件：
echo   runtime_real_demo\task.json          - 输入任务
echo   runtime_real_demo\plan.json          - Claude 规划
echo   runtime_real_demo\result.json        - Codex 执行结果
echo   runtime_real_demo\verdict.json       - Claude 审查
echo   runtime_real_demo\report.json        - 最终报告
echo   runtime_real_demo\.prompt_*.txt      - 原始 Prompt
echo.

pause
