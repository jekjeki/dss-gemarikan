"""Skema Pydantic (kontrak request/response API) DSS GEMARIKAN.

Satu-satunya sumber kebenaran bentuk payload API.
Login menerima 'username' ATAUPUN 'email' (alias kompatibilitas UI lama),
karena model User terkini memakai kolom 'username' (tanpa kolom email).
"""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field, model_validator

# ---------------------------------------------------------------------------
# Autentikasi & pengguna
# ---------------------------------------------------------------------------


class LoginRequest(BaseModel):
    """Payload login.

    UI boleh mengirim {"username": ..., "password": ...} atau
    {"email": ..., "password": ...} — nilai 'email' diperlakukan
    sebagai username saat lookup ke database.
    """

    username: Optional[str] = Field(default=None, max_length=120)
    email: Optional[str] = Field(default=None, max_length=120)
    password: str = Field(min_length=1, max_length=128)

    @property
    def login_name(self) -> str:
        """Identitas login yang dipakai untuk lookup user."""
        return (self.username or self.email or "").strip()

    @model_validator(mode="after")
    def _require_identity(self) -> "LoginRequest":
        if not self.login_name:
            raise ValueError("Field 'username' wajib diisi.")
        return self


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    full_name: str = Field(default="", max_length=120)
    role: str = Field(default="viewer", max_length=20)
    password: str = Field(min_length=6, max_length=128)


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, max_length=120)
    role: Optional[str] = Field(default=None, max_length=20)
    is_active: Optional[bool] = None
    password: Optional[str] = Field(default=None, min_length=6, max_length=128)


# ---------------------------------------------------------------------------
# Master data
# ---------------------------------------------------------------------------


class RegionCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    province: str = Field(default="", max_length=120)
    code: Optional[str] = Field(default=None, max_length=20)


class CommodityCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    unit: str = Field(default="kg", max_length=20)
    code: Optional[str] = Field(default=None, max_length=30)


# ---------------------------------------------------------------------------
# Rekomendasi (input decision engine — 6 field wajib sesuai rules engine)
# ---------------------------------------------------------------------------


class RecommendationRequest(BaseModel):
    """Input decision engine.

    `supply_context` boleh dikosongkan bila `diagnosis_answers` mengirim jawaban
    indikator lapangan: kategorinya diturunkan di tahap diagnosis (server-side),
    memakai aturan pada rules YAML. Mengirim kategori jadi tetap didukung agar
    klien lama tidak putus.
    """

    region_context: str = Field(min_length=3, max_length=160)
    target_group: str = Field(min_length=1, max_length=60)
    priority_barrier: str = Field(min_length=1, max_length=60)
    supply_context: str | None = Field(default=None, max_length=60)
    institutional_feasibility: str = Field(min_length=1, max_length=60)
    budget_level: str = Field(min_length=1, max_length=60)
    diagnosis_answers: dict[str, dict[str, str]] | None = None


# ---------------------------------------------------------------------------
# Feedback / Learning
# ---------------------------------------------------------------------------


class FeedbackCreate(BaseModel):
    score: int = Field(ge=1, le=5)
    notes: str = Field(default="", max_length=500)