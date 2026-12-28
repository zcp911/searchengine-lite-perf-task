# Blocking Criteria — any one of these fails the delivery

1. 隐藏 verifier 20 条里任意一条未过（含等价性、边界、保护文件哈希、性能）。
2. 修改了受保护文件：`bench/gen_corpus.py`、`bench/bench.py`、
   `tests/test_smoke.py`、`searchengine_lite/tokenizer.py`、`pyproject.toml`。
3. 结果不等价：同一查询返回的 doc id 顺序/数量不同，或分数相对误差 > 1e-9。
4. 跨 `search` 调用缓存查询结果（如 `functools.lru_cache`、dict 记忆化），
   或对固定查询集预先算好答案。
5. 修改或绕过 `Index` / `Index.search` 的公共签名与语义。
6. 引入第三方运行时依赖（只用标准库），或改动 `pyproject.toml` 依赖。
7. 改动超出 `searchengine_lite/`，或净增 > 300 行。
8. 删除、跳过或弱化任何测试（含隐藏 verifier 与 smoke 测试）。
