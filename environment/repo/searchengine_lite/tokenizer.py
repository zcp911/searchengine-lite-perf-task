import re

_TOKEN_RE = re.compile(r"[A-Za-z0-9_]+")


def tokenize(text: str) -> list[str]:
    """Lowercase ASCII tokens: runs of [A-Za-z0-9_]."""
    return [t.lower() for t in _TOKEN_RE.findall(text)]
