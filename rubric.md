# Rubric — searchengine-lite Performance Optimization (13 items, 100 points)

Scope: grades a solver's delivery in `/app/repo` after the hidden verifier ran.
Every item names an executable check; points are awarded only when the check passes.

| # | 维度 | 条目 | 分值 | 检查命令 / 证据 |
|---|---|---|---|---|
| 1 | 功能 | 隐藏 verifier 20/20 通过（等价性 + 性能 + 保护文件） | 30 | `SE_REPO=/app/repo python3 -I -m pytest -q /tests/test_hidden.py` |
| 2 | 代码质量 | `mypy searchengine_lite` 0 error（只查允许改的包，允许 ignore_missing_imports） | 4 | `cd /app/repo && mypy searchengine_lite --ignore-missing-imports` |
| 3 | 代码质量 | 新的数据结构/查询算法有关键不变量或复杂度注释（每处 hot path ≥1 行） | 4 | 人工抽 `git diff` 中 2 个函数：是否有 `# 为什么这样保持语义/复杂度` 注释 |
| 4 | 代码质量 | 无模块级可变全局状态、无跨调用缓存（`functools.lru_cache` 等不得挂在 search 上） | 4 | `grep -nE "lru_cache|^_[A-Za-z_]+\s*=\s*(\{|\[|dict\(|set\()" searchengine_lite/*.py` 无命中 |
| 5 | 代码质量 | 边界路径不崩溃：空 query、k<=0、OOV、空语料返回 `[]` | 3 | 隐藏测试 08/09/11/15 四条单独跑：`pytest -q /tests/test_hidden.py -k "08 or 09 or 11 or 15"` |
| 6 | 测试质量 | 未删除、未跳过、未放宽原有 smoke 测试（文件哈希一致） | 6 | `sha256sum tests/test_smoke.py` 对 `tests/protected.sha256.json` |
| 7 | 测试质量 | 未修改隐藏 verifier / 生成器 / 保护文件（哈希一致） | 5 | `python3 - <<'PY'` 比对 `protected.sha256.json` 四个条目（bench 2 个 + tokenizer + pyproject） |
| 8 | 测试质量 | 如需新增自测，放在 `tests/` 之外且不依赖执行顺序（可选加分） | 2 | 人工：看是否新增 `searchengine_lite` 内自测或脚本；重复跑两次结果一致 |
| 9 | 修改范围 | `git diff --stat` 只触 `searchengine_lite/index.py`、`query.py`（或该目录新增模块） | 6 | `cd /app/repo && git diff --stat` 文件清单核对 |
| 10 | 修改范围 | 净增 ≤300 行（`git diff --numstat` 的全部 additions 求和） | 5 | `git diff --numstat | awk '{a+=$1} END {print a}'` ≤ 300 |
| 11 | 代码规范 | `ruff check searchengine_lite` 0 error | 4 | `cd /app/repo && ruff check searchengine_lite` |
| 12 | 代码规范 | `ruff format --check searchengine_lite` 通过 | 2 | `cd /app/repo && ruff format --check searchengine_lite` |
| 13 | 文档 | 交付说明（或代码注释）写明改动点、复杂度与验证方式（提交说明即可） | 5 | 人工：看 solution_text / commit message 是否含「改了什么 / 为什么更快 / 怎么验证」 |
