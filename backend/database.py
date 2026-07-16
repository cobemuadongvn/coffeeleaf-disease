import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


load_dotenv(Path(__file__).resolve().parent / ".env")

DEFAULT_DATABASE_URL = "postgresql+psycopg://coffeeleaf:coffeeleaf_password@localhost:5432/coffeeleaf"
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    predicted_class: Mapped[str] = mapped_column(String(80), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    confidence_level: Mapped[str] = mapped_column(String(20), nullable=False)
    is_reliable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    suggestion: Mapped[str] = mapped_column(Text, nullable=False)
    original_image_path: Mapped[str] = mapped_column(String(500), nullable=False)
    gradcam_image_path: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def serialize_prediction(row: PredictionHistory):
    return {
        "id": row.id,
        "original_filename": row.original_filename,
        "predicted_class": row.predicted_class,
        "confidence": row.confidence,
        "confidence_level": row.confidence_level,
        "is_reliable": row.is_reliable,
        "suggestion": row.suggestion,
        "original_image_path": row.original_image_path,
        "gradcam_image_path": row.gradcam_image_path,
        "created_at": row.created_at.isoformat(),
    }


def create_prediction_history(db: Session, **kwargs):
    row = PredictionHistory(**kwargs)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
