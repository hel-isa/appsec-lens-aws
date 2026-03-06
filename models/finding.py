import enum
from sqlalchemy import Boolean, DateTime, Enum, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from db.postgres import Base


class SeverityLevel(str, enum.Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"
    unknown = "unknown"


class FindingStatus(str, enum.Enum):
    open = "open"
    fixed = "fixed"
    accepted = "accepted"
    muted = "muted"
    unknown = "unknown"


class Finding(Base):
    __tablename__ = "findings"
    __table_args__ = (UniqueConstraint("source_tool", "source_record_id", name="uq_source_record"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    source_tool: Mapped[str] = mapped_column(String(64), index=True)
    source_record_id: Mapped[str] = mapped_column(String(255), index=True)
    cve: Mapped[str | None] = mapped_column(String(64), index=True)
    cwe: Mapped[str | None] = mapped_column(String(64), index=True)
    severity: Mapped[SeverityLevel] = mapped_column(Enum(SeverityLevel), default=SeverityLevel.unknown, index=True)
    status: Mapped[FindingStatus] = mapped_column(Enum(FindingStatus), default=FindingStatus.unknown, index=True)
    application: Mapped[str | None] = mapped_column(String(255), index=True)
    repository: Mapped[str | None] = mapped_column(String(255), index=True)
    asset: Mapped[str | None] = mapped_column(String(255), index=True)
    environment: Mapped[str | None] = mapped_column(String(64), index=True)
    team_owner: Mapped[str | None] = mapped_column(String(255), index=True)
    business_unit: Mapped[str | None] = mapped_column(String(255), index=True)
    first_seen: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True))
    last_seen: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), index=True)
    internet_exposed: Mapped[bool] = mapped_column(Boolean, default=False)
    evidence_url: Mapped[str | None] = mapped_column(Text)
    ticket_id: Mapped[str | None] = mapped_column(String(128), index=True)
    raw_document_id: Mapped[str | None] = mapped_column(String(64), index=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
