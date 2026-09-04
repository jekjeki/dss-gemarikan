"""Model ORM (SQLAlchemy) untuk DSS GEMARIKAN.

File ini adalah SUMBER KEBENARAN skema database.
``app/db.py`` membuat tabel otomatis saat startup dan merekonsiliasi
skema SQLite lama (tabel yang tidak kompatibel di-backup otomatis).
"""
from __future__ import annotations

import datetime
import uuid

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    String,
    Text,
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()

# ---- Konstanta peran (RBAC) ----
ROLE_ADMIN = "admin"
ROLE_OPERATOR = "operator"
ROLE_ANALYST = "analyst"
ROLE_VALIDATOR = "validator"
ROLE_VIEWER = "viewer"
DEFAULT_ROLES = (ROLE_ADMIN, ROLE_OPERATOR, ROLE_ANALYST, ROLE_VALIDATOR, ROLE_VIEWER)

# ---- Konstanta status workflow (draft -> submitted -> validated/rejected -> published) ----
STATUS_DRAFT = "draft"
STATUS_SUBMITTED = "submitted"
STATUS_VALIDATED = "validated"
STATUS_REJECTED = "rejected"
STATUS_PUBLISHED = "published"
WORKFLOW_STATUSES = (
    STATUS_DRAFT,
    STATUS_SUBMITTED,
    STATUS_VALIDATED,
    STATUS_REJECTED,
    STATUS_PUBLISHED,
)


def new_id() -> str:
    """ID unik 32 karakter (uuid4 hex)."""
    return uuid.uuid4().hex


def utcnow() -> datetime.datetime:
    """Timestamp kini (UTC, aware)."""
    return datetime.datetime.now(datetime.timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String(32), primary_key=True, default=new_id)
    username = Column(String(50), unique=True, nullable=False, index=True)
    full_name = Column(String(120), nullable=False, default="")
    role = Column(String(20), nullable=False, default=ROLE_VIEWER)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<User username={self.username!r} role={self.role!r}>"


class Region(Base):
    """Master data wilayah."""

    __tablename__ = "regions"

    id = Column(String(32), primary_key=True, default=new_id)
    code = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    province = Column(String(120), nullable=False, default="")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Region code={self.code!r} name={self.name!r}>"


class Commodity(Base):
    """Master data komoditas ikan."""

    __tablename__ = "commodities"

    id = Column(String(32), primary_key=True, default=new_id)
    code = Column(String(30), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    unit = Column(String(20), nullable=False, default="kg")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Commodity code={self.code!r} name={self.name!r}>"


class DataEntry(Base):
    """Input data (konsumsi/supply/program) dengan workflow validasi."""

    __tablename__ = "data_entries"
    __table_args__ = (
        Index("ix_data_entries_status", "status"),
        Index("ix_data_entries_region_id", "region_id"),
    )

    id = Column(String(32), primary_key=True, default=new_id)
    kind = Column(String(30), nullable=False, default="konsumsi")  # konsumsi | supply | program
    region_id = Column(String(32), ForeignKey("regions.id"), nullable=True)
    commodity_id = Column(String(32), ForeignKey("commodities.id"), nullable=True)
    period = Column(String(20), nullable=False, default="")
    value = Column(Float, nullable=True)
    unit = Column(String(30), nullable=False, default="")
    source = Column(String(160), nullable=False, default="")
    notes = Column(Text, nullable=False, default="")
    status = Column(String(20), nullable=False, default=STATUS_DRAFT)
    created_by = Column(String(32), ForeignKey("users.id"), nullable=True)
    validated_by = Column(String(32), ForeignKey("users.id"), nullable=True)
    reviewer_note = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<DataEntry kind={self.kind!r} status={self.status!r}>"


class Recommendation(Base):
    """Hasil decision engine: 6 aspek MarCom + penjelasan (explainable)."""

    __tablename__ = "recommendations"
    __table_args__ = (
        Index("ix_recommendations_status", "status"),
        Index("ix_recommendations_created_by", "created_by"),
    )

    id = Column(String(32), primary_key=True, default=new_id)
    title = Column(String(160), nullable=False, default="")
    region = Column(String(160), nullable=False, default="")          # konteks wilayah (region_context)
    target_group = Column(String(120), nullable=False)
    priority_barrier = Column(String(120), nullable=False)
    supply_context = Column(String(40), nullable=False)
    institutional_feasibility = Column(String(40), nullable=False)
    budget_level = Column(String(40), nullable=False, default="")
    intervention_id = Column(String(40), nullable=False, default="")  # id intervensi terpilih
    priority_level = Column(String(20), nullable=False, default="")   # rendah | sedang | tinggi
    input_snapshot = Column(Text, nullable=False, default="{}")      # JSON
    reasoning_trace = Column(Text, nullable=False, default="[]")    # JSON
    output_json = Column(Text, nullable=False, default="{}")        # JSON hasil lengkap engine
    confidence_score = Column(Float, nullable=False, default=0.0)
    rule_version = Column(String(40), nullable=False, default="")
    status = Column(String(20), nullable=False, default=STATUS_DRAFT)
    created_by = Column(String(32), ForeignKey("users.id"), nullable=True)
    validated_by = Column(String(32), ForeignKey("users.id"), nullable=True)
    reviewer_note = Column(Text, nullable=False, default="")
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Recommendation id={self.id!r} status={self.status!r}>"


class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = (Index("ix_audit_logs_action", "action"),)

    id = Column(String(32), primary_key=True, default=new_id)
    actor_id = Column(String(32), nullable=True)
    actor_username = Column(String(50), nullable=False, default="system")
    action = Column(String(60), nullable=False)
    entity_type = Column(String(40), nullable=False, default="")
    entity_id = Column(String(32), nullable=False, default="")
    detail = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<AuditLog action={self.action!r} by={self.actor_username!r}>"


class LearningEntry(Base):
    """Learning loop: hasil ukur intervensi untuk perbaikan keputusan."""

    __tablename__ = "learning_entries"
    __table_args__ = (Index("ix_learning_entries_recommendation_id", "recommendation_id"),)

    id = Column(String(32), primary_key=True, default=new_id)
    recommendation_id = Column(String(32), ForeignKey("recommendations.id"), nullable=False)
    indicator = Column(String(160), nullable=False, default="")
    baseline = Column(Float, nullable=True)
    target = Column(Float, nullable=True)
    actual = Column(Float, nullable=True)
    insight = Column(Text, nullable=False, default="")
    created_by = Column(String(32), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<LearningEntry recommendation_id={self.recommendation_id!r}>"