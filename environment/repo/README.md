# searchengine-lite

A tiny in-memory search engine kernel (pure Python standard library).

- `Index(docs)` builds: doc lengths, postings (`term -> [doc_id]`), term positions,
  plus corpus stats (BM25 k1=1.5, b=0.75).
- `Index.search(query, k=10)` supports:
  - `term` — BM25 single-term;
  - `t1 t2` — OR over distinct terms, BM25 summed;
  - `"t1 t2"` — phrase query (contiguous, in order), BM25 over the phrase terms.
- Ranking: score desc, doc_id asc. `k <= 0` or empty query returns `[]`.

Run: `python -m pytest -q tests/test_smoke.py` and `python bench/bench.py`.
