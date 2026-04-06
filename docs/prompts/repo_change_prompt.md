# 仓库改动 Prompt

请基于当前仓库规范进行修改，严格遵守：
1. 先说明本次改动边界与非目标。
2. 仅修改必要文件，避免扩散。
3. 所有行为变化都要补测试。
4. 修改后必须执行：
   - `python scripts/run_all_tests.py`
   - 如涉及 demo 行为，再执行 `python scripts/run_all_demos.py`
5. 输出结果必须包含：
   - 改动文件
   - 测试结果
   - 回归结果
   - review 总结
   - 剩余风险
