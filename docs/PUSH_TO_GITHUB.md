# Push 到 GitHub

如果当前环境没法直接替你写入 GitHub，可在本地这样同步：

```bash
git init
git branch -M main
git remote add origin https://github.com/samlaiyx/Multi-agent.git
git add .
git commit -m "feat: add progressive codex claude multi-agent demos"
git push -u origin main
```

如果远端已经有内容：

```bash
git pull --rebase origin main
git add .
git commit -m "feat: add progressive codex claude multi-agent demos"
git push origin main
```

## 推送前建议
- 先执行 `python scripts/run_all_tests.py`
- 再执行 `python scripts/run_all_demos.py`
- 确认 runtime 目录里没有不该提交的临时输出
