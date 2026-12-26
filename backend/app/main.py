"""Thin end-to-end slice: UI -> API -> model -> explanation -> history."""
from __future__ import annotations

import logging
import os
import secrets
import time
from pathlib import Path

import joblib
from fastapi import Cookie, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.app.schemas import HistoryItem, PredictionRequest, PredictionResponse
from backend.app.storage import History
from ml.model import SpamModel
from ml.preprocess import PREPROCESSING_VERSION, detect_language

ROOT = Path(__file__).resolve().parents[2]
EVALUATED_LANGUAGES = {"en"}      # extended only after a per-language evaluation
MIN_COVERAGE = 0.5                # share of known words; validated in the PoC
log = logging.getLogger("sms")


def create_app(model: SpamModel | None = None, database_url: str | None = None) -> FastAPI:
    app = FastAPI(title="SMS Spam Check API", version="1.0.0-pa2")
    if model is None:
        model = joblib.load(os.getenv("MODEL_PATH", ROOT / "models" / "model.joblib"))
    if model.preprocessing != PREPROCESSING_VERSION:
        raise RuntimeError("Model and code use different preprocessing versions")
    history = History(database_url)

    @app.exception_handler(RequestValidationError)
    async def safe_validation_error(_: Request, exc: RequestValidationError):
        # The default handler echoes the submitted value. We never return or log it.
        return JSONResponse(status_code=422, content={"detail": [
            {"field": ".".join(str(p) for p in e["loc"][1:]) or "body", "code": e["type"]}
            for e in exc.errors()]})

    @app.middleware("http")
    async def access_log(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        log.info("%s %s %s %.1fms", request.method, request.url.path, response.status_code,
                 (time.perf_counter() - start) * 1000)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/health")
    def health():
        return {"status": "ok", "model_version": model.version}

    @app.post("/api/v1/predictions", response_model=PredictionResponse, status_code=201)
    def predict(body: PredictionRequest, response: Response, sid: str | None = Cookie(default=None)):
        if not sid:
            sid = secrets.token_urlsafe(32)
            response.set_cookie("sid", sid, httponly=True, samesite="strict",
                                secure=os.getenv("COOKIE_SECURE", "0") == "1", max_age=86400)
        result = model.predict(body.text)
        language = detect_language(body.text)
        evaluated = language in EVALUATED_LANGUAGES and result["coverage"] >= MIN_COVERAGE
        if not evaluated:         # ADR-003: no verdict instead of a confident wrong one
            result |= {"label": "not_evaluated", "probability": None, "explanation": []}
        row = history.add(sid, result["label"], result["probability"], model.version, language)
        return PredictionResponse(
            id=row.id, created_at=row.created_at, model_version=model.version,
            preprocessing_version=model.preprocessing, language=language,
            language_evaluated=evaluated, **result)

    @app.get("/api/v1/predictions", response_model=list[HistoryItem])
    def list_history(sid: str | None = Cookie(default=None)):
        return history.list(sid) if sid else []

    @app.post("/api/v1/predictions/{prediction_id}/flag", status_code=204)
    def flag(prediction_id: str, sid: str | None = Cookie(default=None)):
        if not sid or not history.flag(sid, prediction_id):
            raise HTTPException(404, "Prediction not found")   # same answer for foreign ids

    dist = ROOT / "frontend" / "dist"
    if dist.exists():
        app.mount("/", StaticFiles(directory=dist, html=True), name="ui")
    return app
