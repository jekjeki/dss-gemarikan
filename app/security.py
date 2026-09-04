"""Autentikasi & RBAC tanpa dependensi eksternal.

- Hash password: PBKDF2-HMAC-SHA256 (stdlib hashlib).
- Token: payload "user_id:role:exp" base64url + tanda tangan HMAC-SHA256.
- RBAC: peran admin, petugas, analis, pimpinan, auditor.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from base64 import urlsafe_b64decode, urlsafe_b64encode
from typing import Optional

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.config import SECRET_KEY, TOKEN_TTL_SECONDS
from app.db import get_db
from app.models import User

HASH_ITERATIONS = 120_000

ROLES = ("admin", "operator", "analyst", "validator", "viewer")


def hash_password(password: str, salt: Optional[bytes] = None) -> str:
    salt = salt or secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, HASH_ITERATIONS)
    return f"pbkdf2_sha256${HASH_ITERATIONS}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, iters, salt_hex, hash_hex = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iters)
        )
        return hmac.compare_digest(dk.hex(), hash_hex)
    except (ValueError, TypeError):
        return False


def create_token(user_id: str, role: str, ttl: Optional[int] = None) -> str:
    exp = int(time.time()) + (ttl if ttl is not None else TOKEN_TTL_SECONDS)
    payload = f"{user_id}:{role}:{exp}"
    body = urlsafe_b64encode(payload.encode("utf-8")).decode("ascii")
    sig = hmac.new(SECRET_KEY.encode("utf-8"), body.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


def parse_token(token: str) -> Optional[dict]:
    try:
        body, sig = token.split(".", 1)
    except ValueError:
        return None
    expected = hmac.new(SECRET_KEY.encode("utf-8"), body.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, sig):
        return None
    try:
        user_id, role, exp = urlsafe_b64decode(body.encode("ascii")).decode("utf-8").split(":")
        if int(exp) < int(time.time()):
            return None
    except Exception:
        return None
    return {"user_id": user_id, "role": role}


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token tidak ditemukan.")
    info = parse_token(auth[len("Bearer "):])
    if info is None:
        raise HTTPException(status_code=401, detail="Token tidak valid atau kedaluwarsa.")
    user = db.get(User, info["user_id"])
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Akun tidak aktif.")
    if user.role != info["role"]:
        raise HTTPException(status_code=401, detail="Token tidak konsisten dengan peran akun.")
    return user


def require_roles(*roles: str):
    def dependency(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=403,
                detail=f"Akses ditolak: membutuhkan peran {', '.join(roles)}.",
            )
        return user

    return dependency