"""Unit tests: preprocessing, explanation fidelity and split integrity."""
import json
import random

import pytest

from ml.data import MANIFEST
from ml.preprocess import analyze, detect_language, features_with_spans, tokenize


def test_placeholders_and_spans():                                   # AT-04
    text = "WIN £500! Visit www.prize.com or call +44 7700 900123"
    tokens = tokenize(text)
    assert [t.text for t in tokens] == ["win", "£", "<num>", "!", "visit", "<url>", "or", "call", "<num>"]
    assert text[tokens[5].start:tokens[5].end] == "www.prize.com"


def test_spans_point_at_the_original_words():                        # AT-04
    text = "Сәлем, қалың қалай?"
    for feature, start, end in features_with_spans(text):
        if " " not in feature:
            assert text[start:end].lower() == feature


@pytest.mark.parametrize("text,lang", [("Call me later", "en"), ("Привет, как дела", "ru"),
                                       ("Сәлем, қалайсың", "kk"), ("12345 !!!", "und")])
def test_language_routing(text, lang):                               # AT-07
    assert detect_language(text) == lang


def test_explanation_adds_up_to_the_score(model):                    # AT-03
    words = "win free prize now see you home tomorrow claim cash www.prize.com 500 unknownword".split()
    rng = random.Random(1)
    for _ in range(50):
        text = " ".join(rng.choices(words, k=rng.randint(1, 12)))
        total = sum(model.contributions(text).values()) + model.intercept
        assert total == pytest.approx(model.score(text), abs=1e-9)


def test_explanation_only_names_words_of_the_message(model):         # AT-03
    text = "claim your free prize now"
    reasons = model.explain(text)
    assert 1 <= len(reasons) <= 5
    assert {r["feature"] for r in reasons} <= set(analyze(text))


def test_split_parts_do_not_overlap():                               # AT-12
    m = json.loads(MANIFEST.read_text())
    parts = [set(m["parts"][p]["row_ids"]) for p in ("train", "val", "test")]
    assert not (parts[0] & parts[1] or parts[0] & parts[2] or parts[1] & parts[2])
    assert sum(map(len, parts)) == m["after_dedup"]


def test_poc_did_not_score_the_test_split():                         # AT-12
    r = json.loads((MANIFEST.parent / "poc_results.json").read_text())
    assert r["test_split_scored"] is False
