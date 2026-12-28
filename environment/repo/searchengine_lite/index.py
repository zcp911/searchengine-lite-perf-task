"""Index construction.

The index stores the raw documents, per-document token counts and an
inverted *document* list per term (which documents contain the term).
It does NOT store term frequencies or positions.
"""

from .tokenizer import tokenize

BM25_K1 = 1.5
BM25_B = 0.75


class Index:
    """In-memory search index.

    Public attributes (kept stable):
        doc_count: int
        avgdl: float
        doc_lens: list[int]
        postings: dict[str, list[int]]   # term -> ascending doc ids (tf NOT stored)
    """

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

    def search(self, query: str, k: int = 10):
        from .query import search

        return search(self, query, k)
