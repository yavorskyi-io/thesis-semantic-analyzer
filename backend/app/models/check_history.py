import uuid
from datetime import datetime
from enum import Enum
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class CheckType(str, Enum):
    SINGLE_TOPIC = "single_topic"
    BATCH = "batch"
    DOCUMENT_COMPARE = "document_compare"


class RiskStatus(str, Enum):
    UNIQUE = "unique"
    MODERATE = "moderate"
    HIGH_RISK = "high_risk"


class CheckHistory(Base):
    __tablename__ = "check_history"
    __table_args__ = (
        CheckConstraint(
            "check_type IN ('single_topic', 'batch', 'document_compare')",
            name="ck_check_history_type",
        ),
        CheckConstraint(
            "status IS NULL OR status IN ('unique', 'moderate', 'high_risk')",
            name="ck_check_history_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    check_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    query_title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    max_similarity: Mapped[float | None] = mapped_column(Float, nullable=True)
    uniqueness_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    details: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), index=True
    )
