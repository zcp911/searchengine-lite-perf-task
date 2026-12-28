"""Pristine copy of the original baseline (reference oracle for the verifier).

Do not edit. Independent of the candidate's repo: hidden tests compare the
candidate's search results against this reference implementation.
"""
import math
import re

_TOKEN_RE = re.compile(r"[A-Za-z0-9_]+")
BM25_K1 = 1.5
BM25_B = 0.75


def tokenize(text):
    return [t.lower() for t in _TOKEN_RE.findall(text)]


def _idf(n_docs, df):
    return math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))


def _bm25(tf, dl, avgdl, idf):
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


class RefIndex:
    def __init__(self, docs):
        docs = list(docs)
        self.doc_count = len(docs)
        self._docs = docs
        self.doc_lens = [0] * self.doc_count
        postings = {}
        for doc_id, text in enumerate(docs):
            toks = tokenize(text)
            self.doc_lens[doc_id] = len(toks)
            for tok in set(toks):
                lst = postings.get(tok)
                if lst is None:
                    postings[tok] = [doc_id]
                else:
                    lst.append(doc_id)
        self.postings = postings
        self.avgdl = (sum(self.doc_lens) / self.doc_count) if self.doc_count else 0.0

    def search(self, query, k=10):
        if k <= 0:
            return []
        q = (query or "").strip()
        if not q:
            return []
        n_docs = self.doc_count
        avgdl = self.avgdl
        postings = self.postings
        docs = self._docs
        phrase_mode = q.startswith('"') and q.endswith('"') and len(q) >= 2
        terms = tokenize(q[1:-1] if phrase_mode else q)
        if not terms:
            return []
        if phrase_mode:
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
            dl = self.doc_lens[d]
            s = 0.0
            for t in score_terms:
                tf = toks.count(t)
                if tf:
                    s += _bm25(tf, dl, avgdl, idf_by_term[t])
            if s:
                scores[d] = s
        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
        return ranked[:k]
