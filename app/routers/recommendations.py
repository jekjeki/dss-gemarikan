"""Router rekomendasi DSS GEMARIKAN.

Kontrak API:
- POST /api/recommendations            -> jalankan decision engine, simpan, kembalikan hasil.
- GET  /api/recommendations?limit=     -> daftar ringkas riwayat.
- GET  /api/recommendations/{id}       -> detail lengkap (hasil + input snapshot).
- POST /api/recommendations/{id}/export-log -> catat aksi ekspor ke audit.

Seluruh endpoint (kecuali log-export) memerlukan token yang valid.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AuditLog, LearningEntry, Recommendation, User
from app.rules import engine
from app.schemas import FeedbackCreate, RecommendationRequest
from app.security import get_current_user

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


def _intervention_label(intervention_id: str) -> str:
    try:
        interventions = engine.load_rules().get("interventions", {})
        return interventions.get(intervention_id, {}).get("label", intervention_id)
    except Exception:  # noqa: BLE001 - label hanya pelengkap
        return intervention_id


def _usernames(db: Session, recs: list[Recommendation]) -> dict[str, str]:
    """Peta user.id -> username agar UI tidak menampilkan UUID mentah."""
    ids = {r.created_by for r in recs if r.created_by}
    if not ids:
        return {}
    rows = db.query(User.id, User.username).filter(User.id.in_(ids)).all()
    return {uid: uname for uid, uname in rows}


def _summary(rec: Recommendation, names: dict[str, str] | None = None) -> dict:
    names = names or {}
    return {
        "id": rec.id,
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "created_by": names.get(rec.created_by, rec.created_by or "system"),
        "region": rec.region,
        "target_group": rec.target_group,
        "priority_barrier": rec.priority_barrier,
        "intervention_id": rec.intervention_id,
        "intervention": _intervention_label(rec.intervention_id),
        "priority_level": rec.priority_level,
        "confidence": rec.confidence_score,
    }


def _detail(rec: Recommendation) -> dict:
    try:
        result = json.loads(rec.output_json) if rec.output_json else {}
    except (TypeError, ValueError):
        result = {}
    return {
        "id": rec.id,
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "created_by": rec.created_by or "system",
        "region": rec.region,
        "rule_version": rec.rule_version,
        "result": result,
        "input": json.loads(rec.input_snapshot) if rec.input_snapshot else result.get("input_snapshot", {}),
    }


@router.post("", status_code=201)
def create_recommendation(
    req: RecommendationRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    raw = req.model_dump()
    try:
        result = engine.evaluate(raw)
    except engine.DecisionInputError as exc:
        raise HTTPException(status_code=422, detail=exc.errors)

    rec_id = uuid.uuid4().hex  # 32 karakter (uuid4 hex)
    result["id"] = rec_id
    result["created_at"] = datetime.now(timezone.utc).isoformat()

    # Pakai nilai hasil tahap diagnosis, bukan input mentah: supply_context bisa
    # saja diturunkan dari jawaban indikator dan belum terisi di request.
    snap = result["input_snapshot"]
    rec = Recommendation(
        id=rec_id,
        region=snap["region_context"],
        target_group=snap["target_group"],
        priority_barrier=snap["priority_barrier"],
        supply_context=snap["supply_context"],
        institutional_feasibility=snap["institutional_feasibility"],
        budget_level=snap["budget_level"],
        intervention_id=result["recommended_intervention"]["id"],
        priority_level=result["marcom"]["priority_level"],
        input_snapshot=json.dumps(
            {**result["input_snapshot"], "diagnosis_answers": result.get("diagnosis_answers", {})},
            ensure_ascii=False,
        ),
        reasoning_trace=json.dumps(result["reasoning_trace"], ensure_ascii=False),
        output_json=json.dumps(result, ensure_ascii=False),
        confidence_score=result["confidence_score"],
        rule_version=result["rule_version"],
        created_by=user.id,
    )
    db.add(rec)
    db.add(
        AuditLog(
            action="recommendation.created",
            actor_username=user.username,
            detail=(
                f"id={rec_id} region={snap['region_context']} "
                f"rule={result['rule_version']}"
            ),
        )
    )
    db.commit()
    return result


@router.get("")
def list_recommendations(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    recs = (
        db.query(Recommendation)
        .order_by(Recommendation.created_at.desc())
        .limit(limit)
        .all()
    )
    names = _usernames(db, recs)
    return [_summary(r, names) for r in recs]


@router.get("/{rec_id}")
def get_recommendation(
    rec_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rec = db.get(Recommendation, rec_id)
    if rec is None:
        raise HTTPException(status_code=404, detail="Rekomendasi tidak ditemukan.")
    return _detail(rec)


@router.post("/{rec_id}/export-log")
def log_export(
    rec_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rec = db.get(Recommendation, rec_id)
    if rec is None:
        raise HTTPException(status_code=404, detail="Rekomendasi tidak ditemukan.")
    db.add(
        AuditLog(
            action="recommendation.exported",
            actor_username=user.username,
            detail=f"id={rec_id}",
        )
    )
    db.commit()
    return {"status": "logged", "id": rec_id}


@router.post("/{rec_id}/feedback")
def create_feedback(
    rec_id: str,
    req: FeedbackCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rec = db.get(Recommendation, rec_id)
    if rec is None:
        raise HTTPException(status_code=404, detail="Rekomendasi tidak ditemukan.")
    entry = LearningEntry(
        recommendation_id=rec_id,
        indicator="user_feedback",
        target=float(req.score),
        insight=req.notes,
        created_by=user.id,
    )
    db.add(entry)
    db.add(
        AuditLog(
            action="feedback.created",
            actor_username=user.username,
            detail=f"rec_id={rec_id} score={req.score}",
        )
    )
    db.commit()
    return {"status": "ok", "id": entry.id}