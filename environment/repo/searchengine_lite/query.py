"""Query execution (correct, straightforward, slow).

Term frequencies are counted by re-tokenizing each candidate document at
query time; phrase matching re-tokenizes candidates and scans their tokens;
the final ranking is a full sort of all scored candidates.
"""

import math

from .index import BM25_B, BM25_K1
from .tokenizer import tokenize


def _idf(n_docs: int, df: int) -> float:
    return math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))


def _bm25(tf: int, dl: int, avgdl: float, idf: float) -> float:
    denom = tf + BM25_K1 * (1.0 - BM25_B + BM25_B * dl / avgdl)
    return idf * tf * (BM25_K1 + 1.0) / denom


def _dedupe(terms):
    seen = set()
    out = []
    for t in terms:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def _has_phrase(toks, phrase):
    n = len(phrase)
    limit = len(toks) - n + 1
    if limit <= 0:
        return False
    first = phrase[0]
    for i in range(limit):
        if toks[i] == first and toks[i:i + n] == phrase:
            return True
    return False


def search(index, query: str, k: int = 10):
    if k <= 0:
        return []
    q = (query or "").strip()
    if not q:
        return []
    n_docs = index.doc_count
    avgdl = index.avgdl
    postings = index.postings
    docs = index._docs

    phrase_mode = q.startswith('"') and q.endswith('"') and len(q) >= 2
    terms = tokenize(q[1:-1] if phrase_mode else q)
    if not terms:
        return []

    if phrase_mode:
        # candidate docs: those containing every phrase term
        cand_set = None
        for t in terms:
            ids = postings.get(t)
            if not ids:
                return []
            s = set(ids)
            cand_set = s if cand_set is None else (cand_set & s)
            if not cand_set:
                return []
        cand = sorted(cand_set)
        matched = [d for d in cand if _has_phrase(tokenize(docs[d]), terms)]
        score_terms = _dedupe(terms)
    else:
        score_terms = _dedupe(terms)
        union = set()
        for t in score_terms:
            ids = postings.get(t)
            if ids:
                union.update(ids)
        matched = sorted(union)

    idf_by_term = {}
    for t in score_terms:
        ids = postings.get(t)
        idf_by_term[t] = _idf(n_docs, len(ids)) if ids else 0.0

    scores = {}
    for d in matched:
        toks = tokenize(docs[d])
        dl = index.doc_lens[d]
        s = 0.0
        for t in score_terms:
            tf = toks.count(t)
            if tf:
                s += _bm25(tf, dl, avgdl, idf_by_term[t])
        if s:
            scores[d] = s

    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return ranked[:k]
