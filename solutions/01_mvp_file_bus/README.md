# 01 MVP File Bus

最简单版本。

## 思路
- Supervisor 写入 task artifact
- Claude 先出 plan
- Codex 按 plan 执行
- Claude 再做 review
- 最终产出 report

## 运行
```bash
python solutions/01_mvp_file_bus/run_demo.py
```

## 目录关注点
- `mvp_orchestrator.py`
- `run_demo.py`
- `tests/test_mvp.py`
- `runtime/`
