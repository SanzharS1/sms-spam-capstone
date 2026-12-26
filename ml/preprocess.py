"""Shared deterministic preprocessing (version PRE-1.0).

Training and inference import the SAME analyzer, so the model never sees text
prepared in two different ways. Every token keeps its character span in the
original message, which lets the UI highlight the words behind a decision.
"""
from __future__ import annotations

import re
from typing import NamedTuple

PREPROCESSING_VERSION = "PRE-1.0"

# Order matters: a URL must be recognised before the words inside it.
_TOKEN = re.compile(
    r"(?P<url>(?:https?://|www\.)\S+|\b[\w-]+(?:\.[\w-]+)*\.(?:com|net|org|co|uk|kz|ru|tv|info|biz)\b(?:/\S*)?)"
    r"|(?P<email>[\w.+-]+@[\w-]+\.[\w.-]+)"
    r"|(?P<num>\+?\d[\d\s,.\-()]*\d|\d)"
    r"|(?P<sym>[£$€₸!])"
    r"|(?P<word>[^\W\d_]{2,})",
    re.IGNORECASE | re.UNICODE,
)
_PLACEHOLDER = {"url": "<url>", "email": "<email>", "num": "<num>"}
_KAZAKH = set("әғқңөұүһі")


class Token(NamedTuple):
    text: str
    start: int
    end: int


def tokenize(message: str) -> list[Token]:
    """Split a message into normalised tokens with their original spans."""
    tokens = []
    for m in _TOKEN.finditer(message):
        kind = m.lastgroup
        text = _PLACEHOLDER.get(kind) or m.group().lower()
        tokens.append(Token(text, m.start(), m.end()))
    return tokens


def features_with_spans(message: str) -> list[tuple[str, int, int]]:
    """Word unigrams and bigrams, each with the span it covers."""
    t = tokenize(message)
    out = [(a.text, a.start, a.end) for a in t]
    out += [(f"{a.text} {b.text}", a.start, b.end) for a, b in zip(t, t[1:])]
    return out


def analyze(message: str) -> list[str]:
    """Analyzer passed to TfidfVectorizer."""
    return [f for f, _, _ in features_with_spans(message)]


def detect_language(message: str) -> str:
    """Script-based routing: 'en', 'ru', 'kk' or 'und'. Not a translation step."""
    letters = [c for c in message.lower() if c.isalpha()]
    if not letters:
        return "und"
    if any(c in _KAZAKH for c in letters):
        return "kk"
    cyrillic = sum("а" <= c <= "я" or c == "ё" for c in letters) / len(letters)
    return "ru" if cyrillic > 0.3 else "en"
