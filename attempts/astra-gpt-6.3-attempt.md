# Strong-model attempt #2 — gpt-6.3-astra (Pirten channel, Codex CLI)

Date: 2026-12-28. Same protocol as attempt #1 (instruction + repo files only, no
hidden tests, no reference patch), but through the Pirten free `gpt-6.3-astra`
endpoint with the Codex CLI (`CODEX_HOME=E:/pirten-work/codex-home`, model
`gpt-6.3-astra`, reasoning effort high), two turns on the same session.

## Setup

- Work copy: `_astra/repo` = copy of `environment/repo` (only `searchengine_lite/index.py`
  and `query.py` were modified by the model; no other file touched).
- Round 1 prompt (Chinese, verbatim):

     你在 E:/pirten-work 工作区。这是一个性能优化任务：读 agent-market/deliverables/22950/instruction.md（完整题面），
     读 agent-market/deliverables/22950/environment/repo 下的代码（基线实现）。请把 .../_astra/repo 当作你的工作副本：
     只修改其中 searchengine_lite/index.py 和 searchengine_lite/query.py 两个文件（可新增模块），让 Index.search 在基准
     工作负载上比基线快至少 10 倍、返回结果与基线完全一致（doc id 顺序相同、分数相对误差 <=1e-9）。约束：只用标准库；
     不改 tokenizer、bench/、tests/、pyproject；净增 <=300 行；不得跨查询缓存结果。改完后用
     python -m bench.bench --docs 6000 --vocab 6000 --queries 200 --runs 3 自测速度，
     python -m pytest -q tests/test_smoke.py 确认 smoke 通过，然后简要汇报改了什么、加速比多少。

- Round 2 prompt (`codex exec resume --last`): check boundary behaviour against
  the baseline (empty / whitespace, k<=0, all-OOV, quoted repeated term, empty corpus,
  k > hits, tie-break) with a throwaway script, fix if needed, report per-type speedups.
- Usage: 111,478 tokens (round 1) + 170,122 tokens (round 2).

## Model's own report (raw)

- `raw/gpt-6.3-astra.round1.txt` — claims 46.0x on the benchmark (1312.2 ms → 28.5 ms),
  smoke 6/6, 3752 differential tests, per-type 49.1x / 76.1x / 37.5x.
- `raw/gpt-6.3-astra.round2.txt` — could not run its boundary script in resume mode
  (Windows sandbox error 5); reviewed round-1 results; no code change.

## Independent verification by the task author (hidden verifier, unchanged)

| Check | Result |
|---|---|
| `SE_REPO=_astra/repo pytest -q tests/test_hidden.py` | **20 / 20 passed** (18.5 s) |
| protected files unchanged | pass (test 16) |
| diff vs baseline | `index.py` +33/-16, `query.py` +42/-86 → 2 files, net **-27** lines |
| speed, 6000 docs × 200 mixed queries (median batch) | baseline 1.805 s → **0.038 s = 47.5x** |
| per type (6000 docs, 2000-query mix, same corpus) | single 0.063 ms/q, OR 0.201 ms/q, phrase 1.03 ms/q |
| approach | precompute per-term BM25 weights + tokenized text at build; posting-driven accumulation; phrase via rare-term posting intersection; heap top-k |

## Notes

- This run was made after the delivery, as an addendum: the bid named
  DeepSeek-V4.1-flash as the attempt model (attempt #1); this second attempt shows a
  second independent mainstream model solving the task, faster (47.5x vs 36x reference,
  26x attempt #1).
- Same conclusion as attempt #1: the 10x threshold is reachable with margin by a strong
  model; partial optimizations do not pass (see `strong-model-attempt.md` reverse checks).
