"""Entry point aplikasi DSS GEMARIKAN (FastAPI + SPA statis).

Perubahan penting:
- Prefix router TIDAK ditambah di sini (masing-masing router sudah lengkap),
  agar URL tidak dobel seperti /api/auth/api/auth/login (penyebab 404 lama).
- SPA fallback catch-all untuk GET non-API: navigasi/refresh ke path seperti
  /dashboard mengembalikan index.html (bukan 404), karena routing dilakukan
  di browser. Path /api/... yang tidak dikenal TETAP 404 JSON supaya error
  API tidak tertutup halaman HTML.
"""
from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.db import init_db
from app.routers import auth, master, recommendations, system

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("gemarikan.main")

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = (BASE_DIR / "static").resolve()

app = FastAPI(
    title="DSS GEMARIKAN",
    version="1.2.2",
    description="Decision Support System Gerakan Memasyarakatkan Makan Ikan",
)


@app.on_event("startup")
def _on_startup() -> None:
    # Pastikan skema + akun demo selalu tersedia, bahkan dengan DB lama.
    init_db()
    api_paths = sorted(
        {
            getattr(route, "path", "")
            for route in app.routes
            if getattr(route, "path", "").startswith("/api")
        }
    )
    log.info("Endpoint API terdaftar: %s", ", ".join(api_paths))


# PENTING: setiap router SUDAH mendefinisikan prefix lengkapnya sendiri
# (auth -> /api/auth, master -> /api/master, recommendations -> /api/recommendations,
# system -> /api/... beserta alias /api/system/... pada decorator-nya).
# JANGAN menambahkan prefix lagi di sini agar URL tidak dobel dan berujung 404.
app.include_router(auth.router)
app.include_router(master.router)
app.include_router(recommendations.router)
app.include_router(system.router)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/{full_path:path}", include_in_schema=False)
def spa_fallback(full_path: str) -> FileResponse:
    """SPA fallback untuk client-side routing.

    - /api/... yang tidak dikenal -> 404 JSON (error API tidak boleh
      tertutup halaman HTML).
    - file nyata di dalam folder static -> disajikan langsung
      (dengan proteksi path traversal).
    - sisanya (mis. /dashboard, /wizard, /history) -> index.html,
      lalu router JavaScript di browser yang mengambil alih tampilan.
    """
    if full_path == "api" or full_path.startswith("api/"):
        raise HTTPException(
            status_code=404, detail=f"Endpoint API tidak ditemukan: /{full_path}"
        )
    if full_path:
        target = (STATIC_DIR / full_path).resolve()
        if STATIC_DIR in target.parents and target.is_file():
            return FileResponse(str(target))
    return FileResponse(str(STATIC_DIR / "index.html"))