# B6 Performance Optimization · 搜索引擎内核 — Harbor task package

Harbor-format task: `searchengine-lite` query-path optimization (≥10x, identical results).

```
task.toml            Harbor metadata
instruction.md       task statement shown to the solver
environment/         Dockerfile + initial repo (slow but correct baseline)
solution/            solve.sh + patch.diff (reference solution)
tests/               hidden verifier: test.sh, test_hidden.py, baseline_ref.py,
                     gen_corpus_ref.py, protected.sha256.json, reward.toml
rubric.md            13 graded items with commands
blocking_criteria.md hard-fail rules
attempts/            strong-model attempt (prompt, raw output, per-test score)
SOURCES.md           provenance and license
verify_local.py      optional local runner (docker not required)
```

Local check without Docker:

    SE_REPO=environment/repo   python -m pytest -q tests/test_hidden.py   # 16 passed, 4 perf failed (expected)
    # apply solution/patch.diff to a git copy of environment/repo, then: 20 passed
