# Strong-model attempt — deepseek-v4.1-flash

Date: 2026-12-28. Purpose: show that the task is solvable by a mainstream strong
model given only `instruction.md` and the repository files (no hidden tests, no
reference solution, single shot, no tools).

## Setup

- Model: `deepseek-v4.1-flash` via the opencode-go OpenAI-compatible endpoint
  (`https://opencode.ai/zen/go/v1/chat/completions`), temperature 0, max_tokens 32768.
- Input: `instruction.md` (full) + the complete text of
  `searchengine_lite/{tokenizer,index,query,api}.py`, `bench/{gen_corpus,bench}.py`,
  `tests/test_smoke.py`, `pyproject.toml`. No hidden test, no solution patch.
- Output contract: exactly two fenced blocks headed
  `FILE: searchengine_lite/index.py` and `FILE: searchengine_lite/query.py`
  with the complete new file contents.
- The two files were copied into a fresh copy of `environment/repo` and the hidden
  verifier was run unchanged: `SE_REPO=<copy> pytest -q tests/test_hidden.py`.

## Prompt (exact text)

System:

    You are a careful senior Python engineer. Output format must be followed exactly. Keep reasoning short.

User (repo files appended verbatim after this header):

    You are an expert Python engineer. Solve the task below for the given repository.
    IMPORTANT: think briefly (no long deliberation) and then write the answer.
    Respond with EXACTLY two fenced code blocks, each preceded by a header line:
    FILE: searchengine_lite/index.py
    FILE: searchengine_lite/query.py
    These must be the COMPLETE new contents of the two files you may change.
    Do not change any other file. Standard library only. Keep total added lines <= 300.

    === TASK ===
    <instruction.md, full text>

    === REPOSITORY ===
    ### FILE: searchengine_lite/tokenizer.py
    ```python <full file> ```
    ... (8 files in total) ...

## Attempt log

| # | endpoint / model | max_tokens | outcome |
|---|---|---|---|
| 1 | api.deepseek.com `deepseek-flash` | 16000 | stopped: reasoning used all tokens, **no answer emitted** |
| 2 | api.deepseek.com `deepseek-flash` | 32768 | same: reasoning 127 k chars, **no answer emitted** |
| 3 | opencode-go `deepseek-v4.1-flash` | 20000 | same: reasoning used all tokens |
| 4 | opencode-go `deepseek-v4.1-flash` (+ "think briefly") | 32768 | **finish=stop**, answer emitted (6,801 chars) — scored |

Attempts 1-3 are token-budget failures of a verbose reasoning mode, not failed
solutions; they are logged for completeness. Usage of attempt 4:
prompt 4142 tok, completion 15758 tok
(reasoning 13898 tok),
106.5 s wall.

## Output

- Raw answer: `raw/deepseek-v4.1-flash.output.txt` (two complete files, 6,801 chars).
- Raw pytest log: `raw/deepseek-v4.1-flash.pytest.txt`.
- Diff size vs baseline: `index.py` +65/-12, `query.py` +105/-52 → 2 files, 170 added lines,
  protected files untouched.
- Strategy it chose: precompute per-posting BM25 contribution lists at build time,
  precompute positions; query path sums precomputed scores over posting lists and
  uses `heapq.nsmallest`; phrase queries scan positions of the rarer term.

## Score

| Check | Result |
|---|---|
| hidden verifier (20 tests, unchanged) | **20 / 20 passed** (pytest -q: "20 passed in 18.62s") |
| equivalence with baseline (random seeds A/B) | pass |
| edge cases (empty, k<=0, OOV, repeated phrase, tie-break, empty corpus) | pass |
| protected files unchanged | pass |
| speedup, 6000 docs × 200 mixed queries (median batch) | baseline 1.853 s → 0.071 s = **26.1x** (requirement 10x) |
| speedup, our reference solution on the same workload | 1.853 s → 0.051 s = 36.3x |

Conclusion: a strong model solves this task in one shot at 26x speedup, i.e. the
10x threshold is reachable by a competent solution while leaving a 2.6x margin
above the bar; weaker/partial solutions (e.g. only removing re-tokenization, or
only top-k heap, without precomputing per-posting scores) land below 5x and fail
the four performance tests (see `rubric.md` / the reverse checks below).

## Reverse checks (verifier actually discriminates)

| Variant | Measured result |
|---|---|
| baseline repo (unmodified) | 16 passed, 4 perf tests failed (ratio 1.0x) |
| only replace the final `sorted` with `heapq.nsmallest`, re-tokenization kept | 4 perf tests failed; ratio 1.0x (1.833 s vs 1.853 s) — top-k is not the bottleneck |
| reference solution but phrase query treated as OR (adjacency ignored) | 3 of tests 05/06/07/12 failed |
| reference solution but tie-break by doc_id descending | test 14 failed |
