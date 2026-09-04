"""Engine, session, dan inisialisasi/rekonsiliasi skema database GEMARIKAN.

SQLite: file DB dibuat OTOMATIS saat startup; tidak perlu install/run DB server.
Tabel lama yang skemanya tidak kompatibel di-backup otomatis ke
``<tabel>_legacy_<timestamp>`` lalu dibuat ulang sesuai ``app/models.py``.
Postgres: set environment variable ``DATABASE_URL`` sebelum menjalankan server.
"""
from __future__ import annotations

import datetime
import logging
from contextlib import contextmanager

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker

from app.config import DATABASE_URL
from app.models import Base

log = logging.getLogger("gemarikan.db")

_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=_connect_args, pool_pre_ping=True)

SessionLocal = sessionmaker(
    bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
)


def get_db():
    """Dependency FastAPI: yield session, pastikan selalu tertutup."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def session_scope():
    """Context manager transaksi untuk kode non-HTTP (seed, tugas latar)."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def _reconcile_sqlite_schema() -> None:
    """Backup tabel SQLite lama yang kehilangan kolom yang dibutuhkan model."""
    if not engine.url.get_backend_name().startswith("sqlite"):
        return
    stamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    existing_tables = set(inspect(engine).get_table_names())
    with engine.begin() as conn:
        for table in Base.metadata.sorted_tables:
            if table.name not in existing_tables:
                continue
            rows = conn.exec_driver_sql(f'PRAGMA table_info("{table.name}")').fetchall()
            existing_cols = {r[1] for r in rows}
            missing = [c.name for c in table.columns if c.name not in existing_cols]
            if not missing:
                continue
            legacy = f"{table.name}_legacy_{stamp}"
            log.warning(
                "Tabel '%s' tidak kompatibel (kolom hilang: %s); di-backup ke '%s'.",
                table.name,
                ", ".join(missing),
                legacy,
            )
            conn.execute(text(f'ALTER TABLE "{table.name}" RENAME TO "{legacy}"'))
            # SQLite me-rename tabel namun TIDAK me-rename nama index buatan
            # (CREATE INDEX); nama index bersifat global, sehingga create_all
            # akan gagal membuat index dengan nama sama. Drop index buatan
            # (origin 'c') milik tabel legacy agar namanya bebas digunakan lagi.
            for idx in conn.exec_driver_sql(f'PRAGMA index_list("{legacy}")').fetchall():
                idx_name, origin = idx[1], idx[3]
                if origin == "c":
                    conn.execute(text(f'DROP INDEX "{idx_name}"'))


def init_db() -> None:
    """Rekonsiliasi skema -> buat tabel -> seed idempoten (aman dipanggil berulang)."""
    _reconcile_sqlite_schema()
    Base.metadata.create_all(bind=engine)
    from app.seed import ensure_seed  # lazy import: menghindari circular import

    ensure_seed()
    log.info("Database siap dipakai: %s", DATABASE_URL)