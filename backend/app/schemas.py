"""API contract v1."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_CHARS = 1000


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(max_length=MAX_CHARS)

    @field_validator("text")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("text is empty")
        return v


class Reason(BaseModel):
    feature: str
    contribution: float
    direction: Literal["spam", "ham"]
    spans: list[list[int]]


class PredictionResponse(BaseModel):
    id: str
    label: Literal["spam", "ham", "not_evaluated"]   # ADR-003: the service may abstain
    probability: float | None
    threshold: float
    explanation: list[Reason]
    language: Literal["en", "ru", "kk", "und"]
    language_evaluated: bool
    coverage: float
    model_version: str
    preprocessing_version: str
    created_at: datetime


class HistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    created_at: datetime
    label: str
    probability: float | None
    model_version: str
    language: str
    flagged_incorrect: bool
