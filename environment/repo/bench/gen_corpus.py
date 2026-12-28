"""Deterministic synthetic corpus + query generator (stdlib only, no external data).

The corpus is vocabulary-only: documents are random word sequences drawn from
a Zipf-like distribution. It is generated, not downloaded; same seed -> same bytes.
"""

import random

_SYLL = ("ka", "lo", "mi", "ne", "ru", "sa", "ti", "vo", "ze", "di",
         "pa", "qu", "xo", "ja", "wi", "be", "cu", "fy", "ga", "ho")


def _make_vocab(vocab_size: int):
    vocab = []
    for i in range(vocab_size):
        a = _SYLL[i % len(_SYLL)]
        b = _SYLL[(i // len(_SYLL)) % len(_SYLL)]
        vocab.append(f"{a}{b}{i:04d}")
    return vocab


def _cum_weights(vocab_size: int):
    cum, s = [], 0.0
    for i in range(vocab_size):
        s += 1.0 / (i + 1) ** 0.9
        cum.append(s)
    return cum


def make_docs(n_docs: int = 5000, vocab_size: int = 8000, seed: int = 7,
              avg_len: int = 90):
    """Return a list of n_docs documents (strings)."""
    rng = random.Random(seed)
    vocab = _make_vocab(vocab_size)
    cum = _cum_weights(vocab_size)
    toks = rng.choices(vocab, cum_weights=cum, k=int(n_docs * avg_len * 1.4))
    docs, idx = [], 0
    for _ in range(n_docs):
        n = max(5, int(avg_len * (0.6 + 0.8 * rng.random())))
        n = min(n, len(toks) - idx)
        docs.append(" ".join(toks[idx:idx + n]))
        idx += n
    return docs


def make_queries(docs, n_queries: int = 500, seed: int = 11):
    """Mixed workload: single-term, 2-3 term OR, quoted phrase."""
    rng = random.Random(seed)
    vocab = sorted({t for d in docs[:200] for t in d.split()})
    vlen = len(vocab)
    qs = []
    for i in range(n_queries):
        r = rng.random()
        if r < 0.40:
            # frequent-ish term: pick by zipf-ish sampling over vocab order
            t = vocab[min(vlen - 1, int(vlen ** rng.random()))]
            qs.append(t)
        elif r < 0.80:
            k = 2 if rng.random() < 0.7 else 3
            terms = {vocab[min(vlen - 1, int(vlen ** rng.random()))] for _ in range(k)}
            qs.append(" ".join(sorted(terms)))
        else:
            doc = docs[rng.randrange(len(docs))].split()
            if len(doc) < 3:
                qs.append(doc[0])
            else:
                start = rng.randrange(len(doc) - 2)
                qs.append('"' + " ".join(doc[start:start + 2]) + '"')
    return qs
