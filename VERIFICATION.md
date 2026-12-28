# Verification report (reproducible)

Runs below were executed twice: on CPython 3.11 (the task's runtime, `uv venv --python 3.11`,
pytest 8.3.4) and on CPython 3.14.9 / pytest 9.2.0 (host Python). Both give the same verdict.

    # setup for 3.11
    uv venv --python 3.11 .venv311 && uv pip install --python .venv311/Scripts/python.exe pytest==8.3.4
    PY=.venv311/Scripts/python.exe

## 1. Initial repository (baseline)

    SE_REPO=$PWD/environment/repo $PY -m pytest -q $PWD/tests/test_hidden.py

    FAILED test_hidden.py::test_17_perf_mixed_workload
    FAILED test_hidden.py::test_18_perf_phrase_workload
    FAILED test_hidden.py::test_19_perf_single_term_workload
    FAILED test_hidden.py::test_20_perf_on_fresh_queries_not_memoized
    4 failed, 16 passed in 20.19s          # CPython 3.11, pytest 8.3.4
    4 failed, 16 passed in 22.02s          # CPython 3.14.9, pytest 9.2.0

The 16 correctness / edge-case / protected-file tests pass; the 4 performance
tests fail with ratio 1.0x (candidate == reference implementation).

## 2. Reference solution

    cp -r environment/repo _refrepo && cd _refrepo && git init -q
    git apply --whitespace=nowarn ../solution/patch.diff
    cd ../tests && SE_REPO=$PWD/../_refrepo $PY -m pytest -q test_hidden.py

    20 passed in 16.16s                    # CPython 3.11
    20 passed in 16.05s                    # CPython 3.14.9

`git diff --numstat` vs baseline: `searchengine_lite/index.py` +22/-21,
`searchengine_lite/query.py` +132/-76 (2 files, 57 net added lines).

## 3. Speed (6000 docs, 200 mixed queries, median of 3 batches)

| code | build | median query batch | speedup |
|---|---|---|---|
| baseline | 0.32 s | 1.853 s | 1.0x |
| reference (solution patch) | 0.67 s | 0.051 s | 36x |
| deepseek-v4.1-flash attempt | 0.96 s | 0.071 s | 26x |
| gpt-6.3-astra attempt (Codex CLI, 2 turns) | 0.60 s | 0.038 s | 47.5x |

Hidden perf tests time candidate and `tests/baseline_ref.py` in the same process
(min-of-2 batches) and require >= 10x on mixed, phrase and single-term workloads
plus a fresh (post-warm-up) query set.

## 4. Public smoke tests

    cd environment/repo && $PY -m pytest -q tests/test_smoke.py   # 6 passed (3.11 and 3.14)
    cd _refrepo        && $PY -m pytest -q tests/test_smoke.py   # 6 passed

## 5. Strong-model attempts

- `attempts/strong-model-attempt.md` — deepseek-v4.1-flash, single shot, given only
  instruction + repo files: 20/20 hidden tests, 26x. Raw output, pytest log, usage in `attempts/raw/`.
- `attempts/astra-gpt-6.3-attempt.md` — gpt-6.3-astra (Codex CLI, 2 turns, Pirten channel):
  20/20 hidden tests, 47.5x, net -27 lines. Raw round outputs in `attempts/raw/`.

## 6. Reverse checks (the verifier discriminates)

| variant | result |
|---|---|
| baseline, only top-k switched to heapq.nsmallest | 4 perf tests still fail (1.0x) |
| reference but phrase query treated as OR | tests 05/06/07/12: 3 of 4 fail |
| reference but tie-break doc_id descending | test 14 fails |


## 7. Packaging notes (post-delivery fixes, commit d... see git log)

- `environment/Dockerfile`: installs `git` explicitly (`python:3.11-slim` has none) —
  the image runs `git init` at build time and `solution/solve.sh` applies the patch with `git apply`.
- `task.toml`: `[verifier] environment_mode = "shared"` so the verifier runs in the same
  container and finds `/app/repo` (the hidden tests default to `SE_REPO=/app/repo`).
