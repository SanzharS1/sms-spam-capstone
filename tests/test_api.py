"""API tests: contract, boundaries, privacy and session isolation."""
import logging

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text

from backend.app.main import create_app
from ml.preprocess import PREPROCESSING_VERSION

URL = "/api/v1/predictions"


def test_prediction_contract(client):                                # AT-01, AT-02
    r = client.post(URL, json={"text": "win a free cash prize now"})
    assert r.status_code == 201
    b = r.json()
    assert b["label"] == "spam" and 0 <= b["probability"] <= 1
    assert (b["probability"] >= b["threshold"]) == (b["label"] == "spam")
    assert b["model_version"] == "fixture-1" and b["preprocessing_version"] == "PRE-1.0"
    assert 1 <= len(b["explanation"]) <= 5


# Boundary values for the 1..1000 character rule, plus invalid classes.
@pytest.mark.parametrize("payload,status", [
    ({"text": "a"}, 201), ({"text": "a" * 999}, 201), ({"text": "a" * 1000}, 201),
    ({"text": "a" * 1001}, 422), ({"text": ""}, 422), ({"text": "   \n"}, 422),
    ({"text": 5}, 422), ({}, 422), ({"text": "ok", "admin": True}, 422)])
def test_input_boundaries(client, payload, status):                  # AT-05
    assert client.post(URL, json=payload).status_code == status


def test_errors_do_not_echo_the_message(client):                     # AT-06
    r = client.post(URL, json={"text": "SECRETMARK" * 200})
    assert r.status_code == 422 and "SECRETMARK" not in r.text


@pytest.mark.parametrize("message,language", [
    ("Ваша карта заблокирована, срочно позвоните", "ru"), ("Сіздің картаңыз бұғатталды", "kk"),
    ("zxqv wvut qqqz", "en")])          # English script, but no known word
def test_service_abstains_without_evaluation(client, message, language):   # AT-07
    b = client.post(URL, json={"text": message}).json()
    assert b["language"] == language and b["language_evaluated"] is False
    assert b["label"] == "not_evaluated" and b["probability"] is None and b["explanation"] == []


def test_no_message_text_in_database_or_logs(client, db_url, caplog):   # AT-08
    markers = [f"MARKER{i:02d}ZQ" for i in range(20)]
    with caplog.at_level(logging.DEBUG):
        for m in markers:
            assert client.post(URL, json={"text": f"free prize {m}"}).status_code == 201
    engine = create_engine(db_url)
    dump = ""
    with engine.connect() as c:
        for table in inspect(engine).get_table_names():
            dump += str(c.execute(text(f"SELECT * FROM {table}")).fetchall())
    assert dump and not any(m.lower() in (dump + caplog.text).lower() for m in markers)


def test_history_is_private_to_the_session(model, db_url):           # AT-09
    app = create_app(model, db_url)
    a, b = TestClient(app), TestClient(app)
    pid = a.post(URL, json={"text": "win a prize"}).json()["id"]
    b.post(URL, json={"text": "see you tomorrow"})
    assert [x["id"] for x in a.get(URL).json()] == [pid]
    assert pid not in [x["id"] for x in b.get(URL).json()]
    assert b.post(f"{URL}/{pid}/flag").status_code == 404
    assert a.post(f"{URL}/{pid}/flag").status_code == 204
    assert a.get(URL).json()[0]["flagged_incorrect"] is True


def test_history_has_no_text_field(client):                          # AT-08
    client.post(URL, json={"text": "win a prize"})
    assert set(client.get(URL).json()[0]) == {"id", "created_at", "label", "probability",
                                              "model_version", "language", "flagged_incorrect"}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "model_version": "fixture-1"}


def test_service_refuses_model_with_other_preprocessing(model, db_url):   # AT-02, REQ-N-07
    model.preprocessing = "PRE-0.9"
    try:
        with pytest.raises(RuntimeError):
            create_app(model, db_url)
    finally:
        model.preprocessing = PREPROCESSING_VERSION


@pytest.mark.parametrize("shift,label", [(-0.01, "spam"), (0.01, "ham")])   # AT-02
def test_label_follows_the_threshold(model, db_url, shift, label):
    text = "Claim your free prize now"
    old, model.threshold = model.threshold, model.score(text) + shift
    try:
        r = TestClient(create_app(model, db_url)).post(URL, json={"text": text}).json()
        assert r["label"] == label
    finally:
        model.threshold = old
