"""Router autentikasi & manajemen pengguna (RBAC) DSS GEMARIKAN.

Perbaikan utama penyebab 422 saat login:
- Menerima body JSON maupun form-url-encoded (bahkan tanpa Content-Type).
- Menerima identitas 'username' ATAU 'email' (alias), karena model User
  terkini memakai kolom 'username' dan tidak lagi punya kolom 'email'.
- Respons menyertakan 'token' + alias 'access_token' agar kompatibel
  dengan variasi frontend.
- Semua referensi user.email dihapus (kolom tidak ada di model baru).
"""
from __future__ import annotations

import json
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AuditLog, User
from app.schemas import LoginRequest, UserCreate, UserUpdate
from app.security import (
    ROLES,
    create_token,
    get_current_user,
    hash_password,
    require_roles,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _user_dict(user: User) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        # Alias kompatibilitas: UI lama mungkin membaca 'email'.
        "email": user.username,
        "full_name": user.full_name,
        "role": user.role,
        "is_active": user.is_active,
    }


def _friendly_errors(exc: ValidationError) -> list[dict]:
    """Ubah ValidationError Pydantic menjadi pesan 422 yang mudah dibaca."""
    errors: list[dict] = []
    for err in exc.errors():
        loc = [str(part) for part in err.get("loc", ()) if part != "body"]
        errors.append(
            {
                "field": loc[-1] if loc else "body",
                "message": err.get("msg", "Nilai tidak valid."),
            }
        )
    return errors


async def _parse_login_payload(request: Request) -> LoginRequest:
    """Parse payload login secara toleran (JSON / form / tanpa content-type)."""
    content_type = request.headers.get("content-type", "").lower()
    payload: dict = {}

    if "application/json" in content_type:
        try:
            data = await request.json()
            if isinstance(data, dict):
                payload = data
        except Exception:
            payload = {}
    else:
        raw = (await request.body()).decode("utf-8", errors="ignore").strip()
        if raw.startswith("{"):
            # Body JSON tapi Content-Type tidak diset dengan benar.
            try:
                data = json.loads(raw)
                if isinstance(data, dict):
                    payload = data
            except Exception:
                payload = {}
        else:
            try:
                form = await request.form()
                payload = dict(form)
            except Exception:
                payload = {}

    try:
        return LoginRequest.model_validate(payload)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=_friendly_errors(exc))


@router.post("/login")
async def login(request: Request, db: Session = Depends(get_db)):
    req = await _parse_login_payload(request)
    name = req.login_name.lower()

    user = db.query(User).filter(func.lower(User.username) == name).first()
    if user is None or not verify_password(req.password, user.password_hash):
        db.add(AuditLog(action="auth.login_failed", detail=f"username={name}"))
        db.commit()
        raise HTTPException(status_code=401, detail="Username atau kata sandi salah.")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Akun dinonaktifkan. Hubungi admin.")

    token = create_token(user.id, user.role)
    db.add(
        AuditLog(
            action="auth.login",
            detail=f"username={user.username} role={user.role}",
        )
    )
    db.commit()
    return {
        "token": token,
        "access_token": token,  # alias gaya OAuth2
        "token_type": "bearer",
        "user": _user_dict(user),
    }


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return _user_dict(user)


@router.get("/users")
def list_users(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):
    users = db.query(User).order_by(User.username).all()
    return [_user_dict(u) for u in users]


@router.post("/users", status_code=201)
def create_user(
    req: UserCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):
    if req.role not in ROLES:
        raise HTTPException(
            status_code=422,
            detail=f"Peran tidak valid. Pilihan: {', '.join(ROLES)}.",
        )
    username = req.username.strip().lower()
    if db.query(User).filter(func.lower(User.username) == username).first():
        raise HTTPException(status_code=409, detail="Username sudah terdaftar.")
    new_user = User(
        id=uuid.uuid4().hex,
        username=username,
        full_name=req.full_name.strip(),
        role=req.role,
        password_hash=hash_password(req.password),
        is_active=True,
    )
    db.add(new_user)
    db.add(
        AuditLog(
            action="user.created",
            detail=f"username={username} role={req.role} by={user.username}",
        )
    )
    db.commit()
    return _user_dict(new_user)


@router.patch("/users/{user_id}")
def update_user(
    user_id: str,
    req: UserUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan.")
    if req.role is not None:
        if req.role not in ROLES:
            raise HTTPException(
                status_code=422,
                detail=f"Peran tidak valid. Pilihan: {', '.join(ROLES)}.",
            )
        if target.id == user.id and req.role != "admin":
            raise HTTPException(
                status_code=409, detail="Tidak dapat mengubah peran akun sendiri."
            )
        target.role = req.role
    if req.full_name is not None:
        target.full_name = req.full_name.strip()
    if req.is_active is not None:
        if target.id == user.id and not req.is_active:
            raise HTTPException(
                status_code=409, detail="Tidak dapat menonaktifkan akun sendiri."
            )
        target.is_active = req.is_active
    if req.password:
        target.password_hash = hash_password(req.password)
    db.add(
        AuditLog(
            action="user.updated",
            detail=f"username={target.username} by={user.username}",
        )
    )
    db.commit()
    return _user_dict(target)