"""Benchmark: median wall time of a batch of mixed queries on a fixed corpus.

Usage:
    python bench/bench.py --docs 5000 --vocab 8000 --queries 500 --runs 3
Prints one line of JSON with build_ms and query_ms (median over runs).
"""

import argparse, json, time
from bench.gen_corpus import make_docs, make_queries
from searchengine_lite import Index


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", type=int, default=5000)
    ap.add_argument("--vocab", type=int, default=8000)
    ap.add_argument("--queries", type=int, default=500)
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    docs = make_docs(args.docs, args.vocab, args.seed)
    qs = make_queries(docs, args.queries, args.seed + 4)

    t0 = time.perf_counter()
    idx = Index(docs)
    build_ms = (time.perf_counter() - t0) * 1000.0

    times = []
    for _ in range(args.runs):
        t0 = time.perf_counter()
        for q in qs:
            idx.search(q, k=10)
        times.append((time.perf_counter() - t0) * 1000.0)
    times.sort()
    print(json.dumps({"build_ms": round(build_ms, 1),
                      "query_ms": round(times[len(times) // 2], 1),
                      "docs": args.docs, "queries": args.queries,
                      "runs": args.runs}))


if __name__ == "__main__":
    main()
