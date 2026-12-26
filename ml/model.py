"""Linear model artifact: scoring, probability and exact explanation."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from ml.preprocess import PREPROCESSING_VERSION, analyze, features_with_spans


@dataclass
class SpamModel:
    vectorizer: TfidfVectorizer
    coef: np.ndarray          # one weight per feature
    intercept: float
    threshold: float          # on the raw score; label = spam if score >= threshold
    platt: tuple[float, float] = (1.0, 0.0)   # probability = sigmoid(a*score + b)
    version: str = "dev"
    preprocessing: str = PREPROCESSING_VERSION
    meta: dict = field(default_factory=dict)

    def score(self, text: str) -> float:
        x = self.vectorizer.transform([text])
        return float((x @ self.coef)[0] + self.intercept)

    def probability(self, score: float) -> float:
        a, b = self.platt
        return 1.0 / (1.0 + math.exp(-max(-60.0, min(60.0, a * score + b))))

    def contributions(self, text: str) -> dict[str, float]:
        """TF-IDF value x coefficient. Their sum plus the intercept IS the score."""
        x = self.vectorizer.transform([text]).tocoo()
        names = self.vectorizer.get_feature_names_out()
        return {names[j]: float(v * self.coef[j]) for j, v in zip(x.col, x.data)}

    def explain(self, text: str, top: int = 5) -> list[dict]:
        spans: dict[str, list[list[int]]] = {}
        for f, s, e in features_with_spans(text):
            spans.setdefault(f, []).append([s, e])
        ranked = sorted(self.contributions(text).items(), key=lambda kv: -abs(kv[1]))
        return [{"feature": f, "contribution": round(c, 4),
                 "direction": "spam" if c > 0 else "ham", "spans": spans[f]}
                for f, c in ranked[:top]]

    def coverage(self, text: str) -> float:
        """Share of the message's word features that the model has ever seen."""
        words = [f for f, _, _ in features_with_spans(text) if " " not in f]
        if not words:
            return 0.0
        vocab = self.vectorizer.vocabulary_
        return sum(w in vocab for w in words) / len(words)

    def predict(self, text: str) -> dict:
        s = self.score(text)
        return {"label": "spam" if s >= self.threshold else "ham",
                "probability": self.probability(s),
                "threshold": self.probability(self.threshold),
                "explanation": self.explain(text),
                "coverage": self.coverage(text)}
