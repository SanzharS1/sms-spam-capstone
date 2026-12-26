"""Data provenance, de-duplication and the frozen split (REQ-F-09, REQ-N-08)."""
from __future__ import annotations

import hashlib
import json
import re
import urllib.request
from pathlib import Path

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "sms.tsv"
MANIFEST = ROOT / "poc" / "results" / "split_manifest.json"

# Text mirror of the UCI SMS Spam Collection (doi:10.24432/C5CC84, CC BY 4.0).
SOURCE_URL = ("https://raw.githubusercontent.com/justmarkham/"
              "pycon-2016-tutorial/master/data/sms.tsv")
SHA256 = "7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d"
SEED = 2026
NEAR_DUPLICATE = 0.90


def download() -> Path:
    if not RAW.exists():
        RAW.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(SOURCE_URL, RAW)
    digest = hashlib.sha256(RAW.read_bytes()).hexdigest()
    if digest != SHA256:
        raise ValueError(f"Unexpected dataset checksum: {digest}")
    return RAW


def load_raw() -> tuple[list[str], np.ndarray]:
    texts, labels = [], []
    for line in download().read_text(encoding="utf-8").split("\n"):
        if line.strip():
            label, text = line.rstrip("\r").split("\t", 1)
            labels.append(1 if label == "spam" else 0)
            texts.append(text)
    return texts, np.array(labels)


def _normalise(text: str) -> str:
    text = re.sub(r"\d+", "0", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def duplicate_groups(texts: list[str]) -> np.ndarray:
    """Group id per message; messages in one group are (near-)duplicates."""
    x = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), dtype=np.float32
                        ).fit_transform([_normalise(t) for t in texts])
    sim = x @ x.T
    sim.data[sim.data < NEAR_DUPLICATE] = 0
    sim.eliminate_zeros()
    exact: dict[str, int] = {}
    groups = connected_components(sim, directed=False)[1]
    # Messages without 3-character n-grams have empty vectors: match them exactly.
    remap = {}
    for i, t in enumerate(texts):
        first = exact.setdefault(_normalise(t), i)
        if groups[first] != groups[i]:
            remap[groups[i]] = groups[first]
    return np.array([remap.get(g, g) for g in groups])


def prepare() -> dict:
    """De-duplicate FIRST, split SECOND. The test part is only counted here."""
    texts, y = load_raw()
    groups = duplicate_groups(texts)
    _, keep = np.unique(groups, return_index=True)
    keep = np.sort(keep)
    train, rest = train_test_split(keep, test_size=0.30, random_state=SEED, stratify=y[keep])
    val, test = train_test_split(rest, test_size=0.50, random_state=SEED, stratify=y[rest])

    # How much leakage would a split WITHOUT de-duplication have caused?
    idx = np.arange(len(texts))
    n_tr, n_rest = train_test_split(idx, test_size=0.30, random_state=SEED, stratify=y)
    leaked = np.isin(groups[n_rest], groups[n_tr])
    return {"texts": texts, "y": y, "train": np.sort(train), "val": np.sort(val),
            "test": np.sort(test), "groups": groups,
            "naive_leak": int(leaked.sum()), "naive_rest": len(n_rest),
            "naive_leak_spam": int((leaked & (y[n_rest] == 1)).sum()),
            "naive_rest_spam": int(y[n_rest].sum())}


def write_manifest(d: dict) -> dict:
    y = d["y"]
    m = {"source": SOURCE_URL, "doi": "10.24432/C5CC84", "licence": "CC BY 4.0",
         "sha256": SHA256, "seed": SEED, "near_duplicate_cosine": NEAR_DUPLICATE,
         "raw_messages": len(y), "raw_spam": int(y.sum()),
         "after_dedup": int(sum(len(d[p]) for p in ("train", "val", "test"))),
         "after_dedup_spam": int(sum(y[d[p]].sum() for p in ("train", "val", "test"))),
         "naive_split_leaked_messages": d["naive_leak"], "naive_split_heldout": d["naive_rest"],
         "naive_split_leaked_spam": d["naive_leak_spam"], "naive_split_heldout_spam": d["naive_rest_spam"],
         "parts": {p: {"n": len(d[p]), "spam": int(y[d[p]].sum()),
                       "row_ids": d[p].tolist()} for p in ("train", "val", "test")}}
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(m, separators=(",", ":")))
    return m
