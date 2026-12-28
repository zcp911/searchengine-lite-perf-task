"""Hidden verifier for the searchengine-lite Performance Optimization task (20 tests).

Run:  SE_REPO=/app/repo pytest -q /tests/test_hidden.py
The reference oracle (baseline_ref.RefIndex) is a pristine copy of the
original slow implementation; results must match it (doc ids exactly,
scores within 1e-9 relative) and the candidate must be >= 10x faster.
"""
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("SE_REPO", "/app/repo"))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))

import gen_corpus_ref as gen            # noqa: E402
import baseline_ref as ref              # noqa: E402
import searchengine_lite as cand        # noqa: E402

SPEEDUP_REQUIRED = 10.0


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _approx_equal(a, b, rel=1e-9):
    if a == b:
        return True
    return abs(a - b) <= rel * max(1.0, abs(a), abs(b))


def _assert_same(cand_res, ref_res, ctx=""):
    assert len(cand_res) == len(ref_res), f"{ctx}: length {len(cand_res)} != {len(ref_res)}"
    for i, ((cd, cs), (rd, rs)) in enumerate(zip(cand_res, ref_res)):
        assert cd == rd, f"{ctx}: rank {i} doc {cd} != {rd}"
        assert _approx_equal(cs, rs), f"{ctx}: rank {i} score {cs} != {rs}"


def _batch_seconds(index, queries, repeats=2):
    for q in queries[:8]:
        index.search(q, 10)
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        for q in queries:
            index.search(q, 10)
        times.append(time.perf_counter() - t0)
    return min(times)


def _corpus_and_queries(n_docs=2500, vocab=4000, seed=101, n_q=250):
    docs = gen.make_docs(n_docs, vocab, seed)
    qs = gen.make_queries(docs, n_q, seed + 7)
    return docs, qs


# --------------------------------------------------------------------------
# correctness (1-16)
# --------------------------------------------------------------------------
def test_01_public_api_surface():
    idx = cand.Index(["a b c", "b c d"])
    assert idx.doc_count == 2
    assert list(idx.doc_lens) == [3, 3]
    assert abs(idx.avgdl - 3.0) < 1e-12
    assert callable(idx.search)
    assert idx.search("b", 10) == idx.search("b", k=10)


def test_02_tokenizer_matches_reference():
    for s in ["Hello, World_2!", "  ", "A-b_c 9", "MiXeD Case TOKENS", ""]:
        from searchengine_lite.tokenizer import tokenize as t_c
        assert t_c(s) == ref.tokenize(s)


def test_03_single_term_equivalence():
    docs, _ = _corpus_and_queries(800, 1200, 5, 1)
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    for t in ["a", "the", docs[0].split()[0], docs[3].split()[1]]:
        _assert_same(ci.search(t, 10), ri.search(t, 10), t)


def test_04_or_query_equivalence():
    docs, qs = _corpus_and_queries(800, 1200, 6, 1)
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    for q in qs[:40] + ["zzz qqq", "the and or"]:
        if q.startswith('"'):
            continue
        _assert_same(ci.search(q, 10), ri.search(q, 10), q)


def test_05_phrase_equivalence():
    docs, qs = _corpus_and_queries(800, 1200, 7, 1)
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    phrases = [q for q in qs if q.startswith('"')][:10]
    toks0 = docs[0].split()
    phrases += ['"' + " ".join(toks0[:2]) + '"', '"zzz"' + "" , '"' + " ".join(toks0[-2:]) + '"']
    for q in phrases:
        _assert_same(ci.search(q, 10), ri.search(q, 10), q)


def test_06_random_queries_match_reference_seed_a():
    docs, qs = _corpus_and_queries(2500, 4000, 101, 250)
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    for q in qs:
        _assert_same(ci.search(q, 10), ri.search(q, 10), q)


def test_07_random_queries_match_reference_seed_b():
    docs, qs = _corpus_and_queries(1800, 3000, 202, 200)
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    for q in qs:
        _assert_same(ci.search(q, 7), ri.search(q, 7), q)


def test_08_empty_and_whitespace_queries():
    idx = cand.Index(["one two", "two three"])
    for q in ["", "   ", "\t\n"]:
        assert idx.search(q, 10) == []


def test_09_k_zero_and_negative():
    idx = cand.Index(["alpha beta", "beta gamma"])
    assert idx.search("beta", 0) == []
    assert idx.search("beta", -3) == []


def test_10_k_larger_than_matches():
    docs = ["alpha beta", "beta", "beta gamma delta"]
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    _assert_same(ci.search("beta", 1000), ri.search("beta", 1000), "k=1000")


def test_11_oov_terms():
    docs = ["alpha beta", "beta gamma"]
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    _assert_same(ci.search("zzzz", 10), ri.search("zzzz", 10), "oov")
    _assert_same(ci.search("beta zzzz", 10), ri.search("beta zzzz", 10), "oov+known")


def test_12_phrase_with_repeated_term():
    docs = ["a a a b", "a b a a", "a a", "b a a"]
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    _assert_same(ci.search('"a a"', 10), ri.search('"a a"', 10), "repeat phrase")


def test_13_duplicate_query_terms_are_deduped():
    docs = ["alpha beta", "beta beta gamma", "alpha"]
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    _assert_same(ci.search("beta beta", 10), ri.search("beta beta", 10), "dup terms")
    _assert_same(ci.search("beta", 10), ri.search("beta", 10), "single")


def test_14_tie_break_doc_id_ascending():
    docs = ["same words here", "same words here", "same words here"]
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    res = ci.search("same", 10)
    assert [d for d, _ in res] == [0, 1, 2]
    assert res == ri.search("same", 10)


def test_15_empty_corpus():
    ci, ri = cand.Index([]), ref.RefIndex([])
    assert ci.search("anything", 10) == []
    assert ri.search("anything", 10) == []
    assert ci.doc_count == 0


def test_16_protected_files_unchanged():
    sums = json.loads((HERE / "protected.sha256.json").read_text())
    for rel, want in sums.items():
        p = REPO / rel
        assert p.exists(), f"missing protected file {rel}"
        got = hashlib.sha256(p.read_bytes()).hexdigest()
        assert got == want, f"protected file modified: {rel}"


# --------------------------------------------------------------------------
# performance (17-20)
# --------------------------------------------------------------------------
def _perf_pair(n_docs=6000, vocab=6000, seed=21, n_q=200):
    docs = gen.make_docs(n_docs, vocab, seed)
    qs = gen.make_queries(docs, n_q, seed + 4)
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    return ci, ri, qs


def test_17_perf_mixed_workload():
    ci, ri, qs = _perf_pair()
    t_ref = _batch_seconds(ri, qs)
    t_cand = _batch_seconds(ci, qs)
    ratio = t_ref / t_cand
    assert ratio >= SPEEDUP_REQUIRED, (
        f"mixed workload speedup {ratio:.1f}x < {SPEEDUP_REQUIRED}x "
        f"(ref {t_ref:.2f}s, candidate {t_cand:.2f}s)")
    # results must still match on the benchmark queries
    for q in qs[:60]:
        _assert_same(ci.search(q, 10), ri.search(q, 10), q)


def test_18_perf_phrase_workload():
    ci, ri, qs = _perf_pair(seed=33)
    phrases = [q for q in qs if q.startswith('"')]
    assert len(phrases) >= 20, len(phrases)
    t_ref = _batch_seconds(ri, phrases)
    t_cand = _batch_seconds(ci, phrases)
    ratio = t_ref / t_cand
    assert ratio >= SPEEDUP_REQUIRED, (
        f"phrase speedup {ratio:.1f}x < {SPEEDUP_REQUIRED}x "
        f"(ref {t_ref:.2f}s, candidate {t_cand:.2f}s)")


def test_19_perf_single_term_workload():
    ci, ri, qs = _perf_pair(seed=44)
    singles = [q for q in qs if " " not in q and '"' not in q]
    assert len(singles) >= 20, len(singles)
    t_ref = _batch_seconds(ri, singles)
    t_cand = _batch_seconds(ci, singles)
    ratio = t_ref / t_cand
    assert ratio >= SPEEDUP_REQUIRED, (
        f"single-term speedup {ratio:.1f}x < {SPEEDUP_REQUIRED}x "
        f"(ref {t_ref:.2f}s, candidate {t_cand:.2f}s)")


def test_20_perf_on_fresh_queries_not_memoized():
    """Speedup must hold on queries never seen before (no answer cache)."""
    docs = gen.make_docs(5000, 5000, 77)
    ci, ri = cand.Index(docs), ref.RefIndex(docs)
    warm = gen.make_queries(docs, 100, 78)
    for q in warm:
        ci.search(q, 10)
    fresh = gen.make_queries(docs, 150, 999)
    t_ref = _batch_seconds(ri, fresh, repeats=1)
    t_cand = _batch_seconds(ci, fresh, repeats=1)
    ratio = t_ref / t_cand
    assert ratio >= SPEEDUP_REQUIRED, (
        f"fresh-query speedup {ratio:.1f}x < {SPEEDUP_REQUIRED}x "
        f"(ref {t_ref:.2f}s, candidate {t_cand:.2f}s)")
