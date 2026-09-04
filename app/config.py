"""Konfigurasi terpusat DSS GEMARIKAN.

Satu-satunya tempat definisi konstanta konfigurasi aplikasi.
Semua modul WAJIB mengambil nilai konfigurasi dari file ini agar
tidak ada lagi ImportError akibat nama konstanta yang hilang.

Setiap nilai dapat ditimpa melalui environment variable.
"""

from __future__ import annotations

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Path dasar
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent  # root proyek
APP_DIR = Path(__file__).resolve().parent          # folder app/

# ---------------------------------------------------------------------------
# Aplikasi
# ---------------------------------------------------------------------------
APP_NAME = os.environ.get("APP_NAME", "DSS GEMARIKAN")
APP_VERSION = os.environ.get("APP_VERSION", "1.0.0")
API_PREFIX = os.environ.get("API_PREFIX", "/api")
DEBUG = os.environ.get("DEBUG", "1") == "1"

# ---------------------------------------------------------------------------
# Database (SQLite default; Postgres/MySQL via DATABASE_URL)
# ---------------------------------------------------------------------------
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./gemarikan.db")

# ---------------------------------------------------------------------------
# Keamanan & autentikasi
# ---------------------------------------------------------------------------
SECRET_KEY = os.environ.get("SECRET_KEY", "gemarikan-dev-secret-change-in-prod")
TOKEN_TTL_SECONDS = int(os.environ.get("TOKEN_TTL_SECONDS", 60 * 60 * 8))  # 8 jam
TOKEN_ALGORITHM = "HS256"
TOKEN_ISSUER = "dss-gemarikan"
PBKDF2_ITERATIONS = int(os.environ.get("PBKDF2_ITERATIONS", 120000))
PBKDF2_HASH_NAME = "sha256"
SALT_BYTES = 16

# ---------------------------------------------------------------------------
# Rules engine
# ---------------------------------------------------------------------------
RULES_PATH = os.environ.get(
    "RULES_PATH", str(APP_DIR / "rules" / "rules_v1.yaml")
)
RULE_VERSION_FALLBACK = "v1.0.0"

# ---------------------------------------------------------------------------
# Server & paging
# ---------------------------------------------------------------------------
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8000"))
DEFAULT_PAGE_SIZE = int(os.environ.get("DEFAULT_PAGE_SIZE", 50))
MAX_PAGE_SIZE = int(os.environ.get("MAX_PAGE_SIZE", 200))

# ---------------------------------------------------------------------------
# Alias / nama lama yang mungkin masih di-import modul lain (PEP 562).
# Menjaga agar ImportError "cannot import name" tidak terulang.
# ---------------------------------------------------------------------------
_ALIASES = {
    "ACCESS_TOKEN_EXPIRE_MINUTES": lambda: TOKEN_TTL_SECONDS // 60,
    "TOKEN_EXPIRE_SECONDS": lambda: TOKEN_TTL_SECONDS,
    "SESSION_TTL_SECONDS": lambda: TOKEN_TTL_SECONDS,
    "PBKDF2_ITERATION": lambda: PBKDF2_ITERATIONS,
    "HASH_ITERATIONS": lambda: PBKDF2_ITERATIONS,
    "HASH_ALGORITHM": lambda: PBKDF2_HASH_NAME,
    "RULES_FILE": lambda: RULES_PATH,
    "RULES_YAML": lambda: RULES_PATH,
    "CORS_ORIGINS": lambda: ["*"],
    "STATIC_DIR": lambda: str(APP_DIR / "static"),
}


def __getattr__(name: str):
    if name in _ALIASES:
        return _ALIASES[name]()
    raise AttributeError(f"module 'app.config' has no attribute {name!r}")