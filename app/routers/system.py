"""Router endpoint sistem: health, rules, statistik dashboard, dan audit log.

Setiap endpoint didaftarkan pada DUA path sekaligus:
- path ringkas   : /api/stats, /api/health, /api/rules, /api/audit
- path berprefix : /api/system/stats, /api/system/health, dst.

Frontend dashboard memakai versi berprefix (/api/system/...); alias ringkas
dipertahankan agar klien lama tidak putus.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AuditLog, Commodity, LearningEntry, Recommendation, Region, User
from app.rules import engine
from app.security import get_current_user

router = APIRouter(tags=["system"])


def _intervention_label(intervention_id: str) -> str:
    """Label intervensi yang mudah dibaca; fallback ke id bila rules gagal dimuat."""
    try:
        interventions = engine.load_rules().get("interventions", {})
        return interventions.get(intervention_id, {}).get("label", intervention_id)
    except Exception:  # noqa: BLE001 - label hanya pelengkap tampilan
        return intervention_id


@router.get("/api/health")
@router.get("/api/system/health")
def health():
    """Health check publik (tidak butuh token) untuk monitoring."""
    return {"status": "ok", "rule_version": engine.load_rules()["version"]}


@router.get("/api/rules")
@router.get("/api/system/rules")
def get_rules():
    """Kembalikan seluruh decision rules aktif (transparansi engine)."""
    return engine.load_rules()


@router.get("/api/stats")
@router.get("/api/system/stats")
def stats(db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Agregat statistik untuk kartu & grafik di dashboard."""
    total = db.query(func.count(Recommendation.id)).scalar() or 0
    total_high = (
        db.query(func.count(Recommendation.id))
        .filter(Recommendation.priority_level == "tinggi")
        .scalar()
        or 0
    )
    avg_conf = db.query(func.avg(Recommendation.confidence_score)).scalar()
    by_priority = (
        db.query(Recommendation.priority_level, func.count(Recommendation.id))
        .group_by(Recommendation.priority_level)
        .all()
    )
    by_barrier = (
        db.query(Recommendation.priority_barrier, func.count(Recommendation.id))
        .group_by(Recommendation.priority_barrier)
        .all()
    )
    recent = (
        db.query(Recommendation)
        .order_by(Recommendation.created_at.desc())
        .limit(5)
        .all()
    )

    total_users = db.query(func.count(User.id)).scalar() or 0
    total_regions = db.query(func.count(Region.id)).scalar() or 0
    total_commodities = db.query(func.count(Commodity.id)).scalar() or 0

    return {
        "total_recommendations": total,
        "total_high_priority": total_high,
        "total_users": total_users,
        "total_regions": total_regions,
        "total_commodities": total_commodities,
        "avg_confidence": round(avg_conf, 2) if avg_conf is not None else None,
        "recommendations_by_priority": {
            p: c for p, c in by_priority if p
        },
        "by_barrier": [{"barrier": b, "count": c} for b, c in by_barrier],
        "recent": [
            {
                "id": r.id,
                "region": r.region,
                "intervention": _intervention_label(r.intervention_id),
                "intervention_id": r.intervention_id,
                "priority": r.priority_level,
                "confidence": r.confidence_score,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in recent
        ],
    }


@router.get("/api/audit")
@router.get("/api/system/audit")
def audit(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Jejak audit terbaru (login, rekomendasi, master data, ekspor)."""
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
    return [
        {
            "id": log.id,
            "created_at": log.created_at.isoformat() if log.created_at else None,
            "actor": log.actor_username or "system",
            "action": log.action,
            "detail": log.detail,
        }
        for log in logs
    ]


@router.get("/api/learning")
@router.get("/api/system/learning")
def learning(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Learning loop: feedback entries for improving decision quality."""
    entries = (
        db.query(LearningEntry)
        .order_by(LearningEntry.created_at.desc())
        .limit(50)
        .all()
    )
    avg = db.query(func.avg(LearningEntry.target)).scalar()
    return {
        "avg": round(avg, 2) if avg is not None else None,
        "items": [
            {
                "id": e.id,
                "recommendation_id": e.recommendation_id,
                "intervention": e.indicator,
                "score": int(e.target) if e.target is not None else None,
                "notes": e.insight,
                "created_by": e.created_by,
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in entries
        ],
    }