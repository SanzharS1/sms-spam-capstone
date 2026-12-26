"""PoC experiment. Protocol: docs/evaluation_protocol.md (fixed before the run).

Run:  python -m ml.poc
The held-out TEST part is never scored here; it stays reserved for Assignment 4.
"""
from __future__ import annotations

import json
import platform
import time
from pathlib import Path

import joblib
import numpy as np
import sklearn
from scipy.stats import beta
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, matthews_corrcoef
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from ml.data import ROOT, SEED, prepare, write_manifest
from ml.model import SpamModel
from ml.preprocess import analyze, detect_language

RESULTS = ROOT / "poc" / "results"
MODEL_PATH = ROOT / "models" / "model.joblib"
MAX_FPR = 0.01      # SC-02
MIN_F1 = 0.90       # SC-01


def tfidf(**kw) -> TfidfVectorizer:
    return TfidfVectorizer(analyzer=analyze, **kw)


def metrics(y, pred) -> dict:
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {"precision": float(tp / (tp + fp)) if tp + fp else 0.0,
            "recall": float(tp / (tp + fn)), "f1": float(f1_score(y, pred, zero_division=0)),
            "fpr": float(fp / (fp + tn)), "mcc": float(matthews_corrcoef(y, pred)),
            "accuracy": float((tp + tn) / len(y)),
            "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn)}


def exact_interval(k, n) -> list[float]:
    """Clopper-Pearson 95 % interval for a proportion."""
    lo = beta.ppf(0.025, k, n - k + 1) if k else 0.0
    hi = beta.ppf(0.975, k + 1, n - k) if k < n else 1.0
    return [float(lo), float(hi)]


def pick_threshold(y, scores) -> float:
    """Best F1 on out-of-fold TRAIN scores subject to FPR <= 1 %."""
    best, best_f1 = float("inf"), -1.0
    for t in np.unique(scores):
        m = metrics(y, (scores >= t).astype(int))
        if m["fpr"] <= MAX_FPR and m["f1"] > best_f1:
            best, best_f1 = float(t), m["f1"]
    return best


def paired_bootstrap(y, a, b, n=2000) -> list[float]:
    """95 % interval of F1(a) - F1(b) on the same resampled messages."""
    rng = np.random.default_rng(SEED)
    d = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        d.append(f1_score(y[i], a[i], zero_division=0) - f1_score(y[i], b[i], zero_division=0))
    return [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]


def main() -> dict:
    t0 = time.time()
    d = prepare()
    manifest = write_manifest(d)
    X = np.array(d["texts"], dtype=object)
    y = d["y"]
    Xtr, ytr, Xva, yva = X[d["train"]], y[d["train"]], X[d["val"]], y[d["val"]]
    cv = StratifiedKFold(5, shuffle=True, random_state=SEED)

    val, preds, fitted = {}, {}, {}
    preds["B0"] = np.zeros_like(yva)
    val["B0"] = metrics(yva, preds["B0"])
    nb = Pipeline([("tfidf", tfidf()), ("clf", MultinomialNB())]).fit(Xtr, ytr)
    preds["B1"] = nb.predict(Xva)
    val["B1"] = metrics(yva, preds["B1"])

    grid = {"clf__C": [0.1, 0.3, 1, 3, 10, 30], "clf__class_weight": [None, "balanced"],
            "tfidf__sublinear_tf": [False, True]}
    for name, clf in {"LR": LogisticRegression(max_iter=2000),
                      "SVM": LinearSVC(random_state=SEED, max_iter=20000)}.items():
        gs = GridSearchCV(Pipeline([("tfidf", tfidf()), ("clf", clf)]), grid,
                          scoring="f1", cv=cv, n_jobs=-1).fit(Xtr, ytr)
        pipe = gs.best_estimator_
        oof = cross_val_predict(pipe, Xtr, ytr, cv=cv, method="decision_function", n_jobs=-1)
        thr = pick_threshold(ytr, oof)
        preds[name] = (pipe.decision_function(Xva) >= thr).astype(int)
        val_m = metrics(yva, preds[name])
        val[name] = val_m | {
            "params": {k: v for k, v in gs.best_params_.items()}, "threshold_score": thr,
            "cv_f1_mean": float(gs.best_score_),
            "cv_f1_std": float(gs.cv_results_["std_test_score"][gs.best_index_]),
            "fpr_ci95": exact_interval(val_m["fp"], val_m["fp"] + val_m["tn"]),
            "recall_ci95": exact_interval(val_m["tp"], val_m["tp"] + val_m["fn"]),
            "f1_gain_vs_B1_ci95": paired_bootstrap(yva, preds[name], preds["B1"])}
        fitted[name] = (pipe, thr, oof)

    # Selection rule declared in Assignment 1, Section 9.
    ok = [n for n in ("LR", "SVM") if val[n]["fpr"] <= MAX_FPR]
    chosen = max(ok, key=lambda n: (round(val[n]["f1"], 4), n == "LR")) if ok else "LR"
    pipe, thr, oof = fitted[chosen]
    platt = (1.0, 0.0)
    if chosen == "SVM":     # map scores to probabilities on out-of-fold TRAIN scores
        cal = LogisticRegression(C=1e6).fit(oof.reshape(-1, 1), ytr)
        platt = (float(cal.coef_[0, 0]), float(cal.intercept_[0]))
    model = SpamModel(pipe["tfidf"], pipe["clf"].coef_.ravel(), float(pipe["clf"].intercept_[0]),
                      thr, platt, version=f"{chosen.lower()}-poc-1", meta={"trained_on": "train split"})
    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    # Explanation fidelity on 50 validation messages.
    err = [abs(sum(model.contributions(t).values()) + model.intercept
               - float(pipe.decision_function([t])[0])) for t in Xva[:50]]
    # In-process latency.
    lat = []
    for t in Xva[:200]:
        s = time.perf_counter(); model.predict(t); lat.append((time.perf_counter() - s) * 1000)

    # Behaviour outside the training language (synthetic messages, NOT an evaluation).
    probe = json.loads((ROOT / "poc" / "synthetic_ru_kk.json").read_text(encoding="utf-8"))
    rows = [{"lang": p["lang"], "intended": p["intended"], "detected": detect_language(p["text"]),
             "coverage": model.coverage(p["text"]), **{k: v for k, v in model.predict(p["text"]).items()
             if k in ("label", "probability")}} for p in probe]

    cov = np.array([model.coverage(t) for t in Xva])
    en_cov = float(cov.mean())
    abstain = np.array([detect_language(t) != "en" for t in Xva]) | (cov < 0.5)
    wrong = [{"row_id": int(i), "type": "missed spam" if t else "blocked ham"}
             for i, t, p in zip(d["val"], yva, preds[chosen]) if t != p]
    out = {
        "protocol": "docs/evaluation_protocol.md", "test_split_scored": False,
        "environment": {"python": platform.python_version(), "scikit_learn": sklearn.__version__,
                        "numpy": np.__version__, "platform": platform.platform()},
        "data": {k: v for k, v in manifest.items() if k != "parts"}
                | {"parts": {k: {"n": v["n"], "spam": v["spam"]} for k, v in manifest["parts"].items()}},
        "validation": val, "selected": chosen,
        "criteria": {"PC-1 F1 >= 0.90": val[chosen]["f1"] >= MIN_F1,
                     "PC-1 F1 above B1": val[chosen]["f1"] > val["B1"]["f1"],
                     "PC-2 FPR <= 1.0 %": val[chosen]["fpr"] <= MAX_FPR,
                     "PC-3 explanation error < 1e-6": max(err) < 1e-6,
                     "PC-4 p95 <= 300 ms": float(np.percentile(lat, 95)) <= 300},
        "explanation_max_abs_error": max(err),
        "latency_ms": {"p50": float(np.percentile(lat, 50)), "p95": float(np.percentile(lat, 95)), "n": len(lat)},
        "platt": platt, "n_features": len(model.coef),
        "english_validation_coverage": en_cov, "language_probe": rows,
        "english_validation_abstained": {"n": int(abstain.sum()), "spam": int(yva[abstain].sum())}, "validation_errors": wrong,
        "runtime_seconds": round(time.time() - t0, 1),
    }
    (RESULTS / "poc_results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(json.dumps({k: out[k] for k in ("data", "validation", "selected", "criteria", "latency_ms",
                                         "explanation_max_abs_error", "english_validation_coverage", "english_validation_abstained",
                                         "runtime_seconds")}, indent=1))
    return out


if __name__ == "__main__":
    main()
