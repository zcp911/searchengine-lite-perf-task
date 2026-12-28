"""Public smoke tests (6). Hidden verifier will be stricter."""

import pytest

from searchengine_lite import Index
from searchengine_lite.tokenizer import tokenize


DOCS = [
    "the quick brown fox jumps over the lazy dog",
    "quick brown Quick fox and another Fox",
    "lazy dogs sleep all day",
    "the alpha beta gamma delta sequence ends here",
]


def test_tokenize_basic():
    assert tokenize("Hello, World_2!") == ["hello", "world_2"]


def test_single_term_ranking():
    idx = Index(DOCS)
    res = idx.search("quick", 10)
    assert [d for d, _ in res] == [1, 0]  # doc 1 has quick twice


def test_tie_break_by_doc_id():
    idx = Index(["foo", "foo", "foo"])
    res = idx.search("foo", 10)
    assert [d for d, _ in res] == [0, 1, 2]


def test_phrase_requires_adjacency():
    idx = Index(DOCS)
    assert [d for d, _ in idx.search('"quick brown"', 10)] == [1, 0]
    assert [d for d, _ in idx.search('"brown lazy"', 10)] == []


def test_unknown_term_returns_empty():
    idx = Index(DOCS)
    assert idx.search("zzzznope", 10) == []


def test_k_zero_and_empty_query():
    idx = Index(DOCS)
    assert idx.search("quick", 0) == []
    assert idx.search("   ", 10) == []
