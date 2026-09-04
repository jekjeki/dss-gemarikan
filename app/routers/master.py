"""Router master data wilayah & komoditas.

Baca: semua pengguna yang login. Tulis/hapus: khusus admin.
Perbaikan:
- Referensi audit memakai user.username (kolom email sudah tidak ada).
- Parameter ID bertipe str (PK uuid hex), bukan int.
- Kolom 'code' yang wajib di model dibuat otomatis dari nama bila kosong.
"""
from __future__ import annotations

import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AuditLog, Commodity, DataEntry, Region, User
from app.rules import engine
from app.schemas import CommodityCreate, RegionCreate
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/master", tags=["master"])


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _slug_base(name: str, fallback: str) -> str:
    base = re.sub(r"[^A-Za-z0-9]+", "", name).upper()[:8]
    return base or fallback


def _unique_code(db: Session, model, name: str, fallback: str, explicit: str | None) -> str:
    """Pakai code eksplisit (409 bila duplikat) atau buat otomatis yang unik."""
    if explicit and explicit.strip():
        code = explicit.strip().upper()
        if db.query(model).filter(model.code == code).first() is not None:
            raise HTTPException(status_code=409, detail=f"Kode '{code}' sudah dipakai.")
        return code
    base = _slug_base(name, fallback)
    code, counter = base, 1
    while db.query(model).filter(model.code == code).first() is not None:
        counter += 1
        code = f"{base}{counter}"
    return code


def _region_dict(region: Region) -> dict:
    return {
        "id": region.id,
        "code": region.code,
        "name": region.name,
        "province": region.province,
        "is_active": region.is_active,
    }


def _commodity_dict(commodity: Commodity) -> dict:
    return {
        "id": commodity.id,
        "code": commodity.code,
        "name": commodity.name,
        "unit": commodity.unit,
        "is_active": commodity.is_active,
    }


# ---------------------------------------------------------------------------
# Options decision engine (untuk wizard diagnosis)
# ---------------------------------------------------------------------------

@router.get("/options")
def get_options(user: User = Depends(get_current_user)):
    """Kembalikan seluruh pilihan untuk wizard diagnosis (dari rules_v1.yaml)."""
    rules = engine.load_rules()
    barriers = rules.get("barriers", [])
    return {
        # Konfigurasi tahap diagnosis (pertanyaan + aturan derivasi) ikut dikirim
        # agar UI membaca satu sumber kebenaran yang sama: rules YAML.
        "diagnosis": rules.get("diagnosis", {}),
        "rule_version": rules.get("version"),
        "target_groups": [
            {
                "id": t["id"],
                "label_id": t["label"],
                "label": t.get("simple", t["label"]),
            }
            for t in rules.get("target_groups", [])
        ],
        "barriers": [
            {"id": b["id"], "tier": i + 1, "label_id": b["label"], "label": b.get("simple", b["label"])}
            for i, b in enumerate(barriers)
        ],
        "supply_contexts": [
            {"id": s["id"], "label_id": s["label"], "label": s.get("simple", s["label"])}
            for s in rules.get("supply_contexts", [])
        ],
        "feasibility_levels": [
            {"id": f["id"], "label_id": f["label"], "label": f.get("simple", f["label"])}
            for f in rules.get("feasibilities", [])
        ],
        "budget_levels": [
            {"id": b["id"], "label_id": b["label"], "label": b.get("simple", b["label"])}
            for b in rules.get("budget_levels", [])
        ],
    }


# ---------------------------------------------------------------------------
# Wilayah
# ---------------------------------------------------------------------------

@router.get("/regions")
def list_regions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    regions = db.query(Region).order_by(Region.name).all()
    return [_region_dict(r) for r in regions]


@router.post("/regions", status_code=201)
def create_region(
    req: RegionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):
    name = req.name.strip()
    if db.query(Region).filter(Region.name == name).first():
        raise HTTPException(status_code=409, detail="Nama wilayah sudah ada.")
    region = Region(
        name=name,
        province=req.province.strip(),
        code=_unique_code(db, Region, name, "REG", req.code),
        is_active=True,
    )
    db.add(region)
    db.add(
        AuditLog(
            action="master.region.created",
            detail=f"name={region.name} by={user.username}",
        )
    )
    db.commit()
    return _region_dict(region)


@router.delete("/regions/{region_id}")
def delete_region(
    region_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):
    region = db.get(Region, region_id)
    if region is None:
        raise HTTPException(status_code=404, detail="Wilayah tidak ditemukan.")
    if db.query(DataEntry).filter(DataEntry.region_id == region_id).first():
        raise HTTPException(
            status_code=409, detail="Wilayah dipakai data entry; tidak dapat dihapus."
        )
    db.delete(region)
    db.add(
        AuditLog(
            action="master.region.deleted",
            detail=f"name={region.name} by={user.username}",
        )
    )
    db.commit()
    return {"status": "deleted", "id": region_id}


# ---------------------------------------------------------------------------
# Komoditas
# ---------------------------------------------------------------------------

@router.get("/commodities")
def list_commodities(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    commodities = db.query(Commodity).order_by(Commodity.name).all()
    return [_commodity_dict(c) for c in commodities]


@router.post("/commodities", status_code=201)
def create_commodity(
    req: CommodityCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):
    name = req.name.strip()
    if db.query(Commodity).filter(Commodity.name == name).first():
        raise HTTPException(status_code=409, detail="Nama komoditas sudah ada.")
    commodity = Commodity(
        name=name,
        unit=req.unit.strip() or "kg",
        code=_unique_code(db, Commodity, name, "KOM", req.code),
        is_active=True,
    )
    db.add(commodity)
    db.add(
        AuditLog(
            action="master.commodity.created",
            detail=f"name={commodity.name} by={user.username}",
        )
    )
    db.commit()
    return _commodity_dict(commodity)


@router.delete("/commodities/{commodity_id}")
def delete_commodity(
    commodity_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):
    commodity = db.get(Commodity, commodity_id)
    if commodity is None:
        raise HTTPException(status_code=404, detail="Komoditas tidak ditemukan.")
    if db.query(DataEntry).filter(DataEntry.commodity_id == commodity_id).first():
        raise HTTPException(
            status_code=409, detail="Komoditas dipakai data entry; tidak dapat dihapus."
        )
    db.delete(commodity)
    db.add(
        AuditLog(
            action="master.commodity.deleted",
            detail=f"name={commodity.name} by={user.username}",
        )
    )
    db.commit()
    return {"status": "deleted", "id": commodity_id}