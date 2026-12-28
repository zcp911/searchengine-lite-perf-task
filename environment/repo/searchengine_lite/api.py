"""Public façade: keep this API unchanged."""

from .index import Index
from .query import search as _search


class Searcher:
    """Thin wrapper some callers use: Searcher(docs).search(q, k)."""

    def __init__(self, docs):
        self.index = Index(docs)

    def search(self, query: str, k: int = 10):
        return _search(self.index, query, k)
