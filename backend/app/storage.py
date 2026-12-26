"""Privacy-minimised history. There is deliberately no column for message text."""
from __future__ import annotations

import hashlib
import os
import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class Prediction(Base):
    __tablename__ = "prediction"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    session_hash: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    label: Mapped[str] = mapped_column(String(13))
    probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    model_version: Mapped[str] = mapped_column(String(40))
    language: Mapped[str] = mapped_column(String(3))
    flagged_incorrect: Mapped[bool] = mapped_column(Boolean, default=False)


def hash_session(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class History:
    def __init__(self, url: str | None = None):
        # SQLite for local runs and tests; PostgreSQL through DATABASE_URL.
        self.engine = create_engine(url or os.getenv("DATABASE_URL", "sqlite:///./history.db"))
        Base.metadata.create_all(self.engine)

    def add(self, session: str, label: str, probability: float | None, version: str, language: str) -> Prediction:
        row = Prediction(id=str(uuid.uuid4()), session_hash=hash_session(session),
                         created_at=datetime.now(timezone.utc), label=label,
                         probability=probability, model_version=version, language=language,
                         flagged_incorrect=False)
        with Session(self.engine, expire_on_commit=False) as s:
            s.add(row)
            s.commit()
        return row

    def list(self, session: str, limit: int = 50) -> list[Prediction]:
        q = (select(Prediction).where(Prediction.session_hash == hash_session(session))
             .order_by(Prediction.created_at.desc()).limit(limit))
        with Session(self.engine) as s:
            return list(s.scalars(q))

    def flag(self, session: str, prediction_id: str) -> bool:
        with Session(self.engine) as s:
            row = s.get(Prediction, prediction_id)
            if row is None or row.session_hash != hash_session(session):
                return False
            row.flagged_incorrect = True
            s.commit()
            return True
