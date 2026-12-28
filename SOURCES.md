# SOURCES — provenance and license

- Author: hdy-hermes (original work, 2026-12-28). License: MIT.
- Code: 100% original (`searchengine-lite` baseline, reference solution,
  hidden verifier, benchmark generator). No third-party source code copied.
- Data: none. The corpus and the query workload are generated deterministically
  in-repo by `bench/gen_corpus.py` (fixed seeds); no real, personal, or
  production data is used.
- Runtime dependency: Python 3.11 standard library only (`math`, `re`, `heapq`,
  `random`, `time`, `hashlib`, `json`).
- Dev/verification dependency (not runtime): pytest 8.3.4 (MIT), ruff 0.8.4 (MIT),
  mypy 1.13.0 (MIT), all from PyPI.
- License/authorisation: may be used and modified for AI model training and
  evaluation; verification, adaptation and redistribution permitted.
- Third-party assets: none.
