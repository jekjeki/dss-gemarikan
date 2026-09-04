"""Seed idempoten database demo GEMARIKAN.

Otomatis dijalankan saat startup via ``app.db.init_db()``,
atau manual: ``python -m app.seed``.
Tidak menghapus data: hanya memastikan akun demo & master data awal ada.
"""
from __future__ import annotations

import sys

from sqlalchemy import inspect as sa_inspect

from app import security as _security
from app.db import SessionLocal, engine
from app.models import Commodity, Region, User, new_id

# Resolusi fungsi hash (nama standar di app/security.py).
_hash_password = (
    getattr(_security, "hash_password", None)
    or getattr(_security, "hash_text", None)
    or getattr(_security, "hash_secret", None)
)
if _hash_password is None:  # pragma: no cover
    raise ImportError("app.security tidak menyediakan fungsi hash_password(...)")

DEMO_USERS = [
    {"username": "admin", "full_name": "Administrator GEMARIKAN", "role": "admin", "password": "admin123"},
    {"username": "operator", "full_name": "Operator Dinas Kelautan", "role": "operator", "password": "operator123"},
    {"username": "analyst", "full_name": "Analyst MarCom", "role": "analyst", "password": "analyst123"},
    {"username": "validator", "full_name": "Validator Data", "role": "validator", "password": "validator123"},
    {"username": "viewer", "full_name": "Viewer Publik", "role": "viewer", "password": "viewer123"},
]

DEMO_REGIONS = [
    {"code": "JKT", "name": "DKI Jakarta", "province": "DKI Jakarta"},
    {"code": "BDG", "name": "Kota Bandung", "province": "Jawa Barat"},
    {"code": "SBY", "name": "Kota Surabaya", "province": "Jawa Timur"},
    {"code": "MKZ", "name": "Kota Makassar", "province": "Sulawesi Selatan"},
    {"code": "PDG", "name": "Kota Padang", "province": "Sumatera Barat"},
]

DEMO_COMMODITIES = [
    {"code": "KEMBUNG", "name": "Ikan Kembung", "unit": "kg"},
    {"code": "BANDENG", "name": "Ikan Bandeng", "unit": "kg"},
    {"code": "LELE", "name": "Ikan Lele", "unit": "kg"},
    {"code": "NILA", "name": "Ikan Nila", "unit": "kg"},
    {"code": "TONGKOL", "name": "Ikan Tongkol", "unit": "kg"},
]


def ensure_seed(session=None) -> None:
    """Pastikan akun demo + master data awal ada (idempoten, tidak menghapus)."""
    own = session is None
    db = session if not own else SessionLocal()
    try:
        for u in DEMO_USERS:
            if db.query(User).filter(User.username == u["username"]).first():
                continue
            db.add(
                User(
                    id=new_id(),
                    username=u["username"],
                    full_name=u["full_name"],
                    role=u["role"],
                    password_hash=_hash_password(u["password"]),
                    is_active=True,
                )
            )
        for r in DEMO_REGIONS:
            if db.query(Region).filter(Region.code == r["code"]).first():
                continue
            db.add(Region(id=new_id(), code=r["code"], name=r["name"], province=r["province"]))
        for c in DEMO_COMMODITIES:
            if db.query(Commodity).filter(Commodity.code == c["code"]).first():
                continue
            db.add(Commodity(id=new_id(), code=c["code"], name=c["name"], unit=c["unit"]))
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        if own:
            db.close()


def main() -> int:
    print("[seed] Menyiapkan database GEMARIKAN ...")
    try:
        from app.db import init_db

        init_db()
        tables = sa_inspect(engine).get_table_names()
        with SessionLocal() as db:
            users = db.query(User).order_by(User.username).all()
            print("[seed] Tabel:", ", ".join(sorted(tables)))
            print("[seed] Akun demo siap:")
            for u in users:
                print(f"   - {u.username} (role={u.role})")
        print("[seed] SELESAI. Database otomatis, tidak perlu di-run terpisah.")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"[seed] GAGAL menyiapkan database: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())