import pytest
from fastapi.testclient import TestClient
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from backend.app.main import create_app
from ml.model import SpamModel
from ml.preprocess import analyze

SPAM = ["win a free prize now call 09061701461", "urgent your account won cash claim at www.prize.com",
        "free entry win cash prize text now", "claim your free ringtone now", "you won a cash prize call now"]
HAM = ["are you coming home for dinner", "see you at the station tomorrow", "ok call me when you are home",
       "thanks for the help with the project", "the meeting is tomorrow at ten"]


@pytest.fixture(scope="session")
def model():
    """Small fixture model: contract tests must not depend on the real corpus."""
    v = TfidfVectorizer(analyzer=analyze)
    clf = LogisticRegression(C=10).fit(v.fit_transform(SPAM + HAM), [1] * 5 + [0] * 5)
    return SpamModel(v, clf.coef_.ravel(), float(clf.intercept_[0]), 0.0, version="fixture-1")


@pytest.fixture
def db_url(tmp_path):
    return f"sqlite:///{tmp_path}/t.db"


@pytest.fixture
def client(model, db_url):
    return TestClient(create_app(model, db_url))
