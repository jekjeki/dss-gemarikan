"""Rule-based decision engine DSS GEMARIKAN.

Deterministik dan data-driven: seluruh logika keputusan berada di rules_v1.yaml
(backbone 7-Tier Barrier, rule eksplisit R-00x, intervensi, kanal/kemitraan).
Urutan evaluasi (sesuai slide & docs/04-architecture.md):
  validasi -> backbone mapping -> rule eksplisit -> supply override
  -> feasibility adjustment -> budget downgrade -> confidence scoring -> output MarCom.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

PRIORITY_ORDER = ["rendah", "sedang", "tinggi"]

REQUIRED_FIELDS = (
    "region_context",
    "target_group",
    "priority_barrier",
    "supply_context",
    "institutional_feasibility",
    "budget_level",
)

ENUM_FIELDS = {
    "target_group": "target_groups",
    "priority_barrier": "barriers",
    "supply_context": "supply_contexts",
    "institutional_feasibility": "feasibilities",
    "budget_level": "budget_levels",
}

_RULES_CACHE: dict[str, dict[str, Any]] = {}


class DecisionInputError(ValueError):
    """Input keputusan tidak valid; `errors` berisi pesan per field."""

    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__("; ".join(errors))


def load_rules(path: str | Path | None = None, use_cache: bool = True) -> dict[str, Any]:
    if path is None:
        path = os.environ.get("GEMARIKAN_RULES_PATH") or str(
            Path(__file__).with_name("rules_v1.yaml")
        )
    key = str(path)
    if use_cache and key in _RULES_CACHE:
        return _RULES_CACHE[key]
    with open(key, "r", encoding="utf-8") as fh:
        rules = yaml.safe_load(fh)
    _RULES_CACHE[key] = rules
    return rules


def clear_cache() -> None:
    _RULES_CACHE.clear()


def _allowed_ids(rules: dict[str, Any], section: str) -> list[str]:
    data = rules[section]
    if isinstance(data, list) and data and isinstance(data[0], dict):
        return [item["id"] for item in data]
    return list(data)


def _by_id(rules_section: list[dict[str, Any]], oid: str) -> dict[str, Any]:
    for item in rules_section:
        if item["id"] == oid:
            return item
    raise DecisionInputError([f"ID tidak ditemukan: {oid}"])


def validate_input(raw: dict[str, Any], rules: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for field in REQUIRED_FIELDS:
        value = raw.get(field)
        if value is None or not str(value).strip():
            errors.append(f"Field wajib '{field}' harus diisi.")
    region = raw.get("region_context")
    if region is not None and str(region).strip() and len(str(region).strip()) < 3:
        errors.append("Field 'region_context' minimal 3 karakter.")
    for field, section in ENUM_FIELDS.items():
        value = raw.get(field)
        if value is None or not str(value).strip():
            continue
        allowed = _allowed_ids(rules, section)
        if value not in allowed:
            errors.append(
                f"Nilai '{field}' tidak valid: '{value}'. Pilihan: {', '.join(allowed)}."
            )
    return errors


def _match_explicit(snapshot: dict[str, str], rules: dict[str, Any]) -> dict[str, Any] | None:
    for rule in rules.get("explicit_rules", []):
        when = rule["when"]
        if all(
            (snapshot[key] in cond) if isinstance(cond, list) else (snapshot[key] == cond)
            for key, cond in when.items()
        ):
            return rule
    return None


def _shift_priority(level: str, steps: int) -> str:
    idx = PRIORITY_ORDER.index(level)
    idx = max(0, min(len(PRIORITY_ORDER) - 1, idx + steps))
    return PRIORITY_ORDER[idx]


def _clamp_score(value: float) -> float:
    return max(0.05, min(0.99, value))


# ---------------------------------------------------------------------------
# Tahap Diagnosis
# ---------------------------------------------------------------------------

#: Empat komponen keputusan yang wajib melewati tahap diagnosis (slide 1 & 2).
#: budget_level sengaja di luar daftar ini: ia perluasan implementasi, bukan
#: salah satu dari empat komponen keputusan pada dokumen sumber.
DIAGNOSIS_COMPONENTS = (
    "target_group",
    "priority_barrier",
    "supply_context",
    "institutional_feasibility",
)


def _derive_from_questions(
    cfg: dict[str, Any], answers: dict[str, Any], field: str
) -> tuple[str, int, int]:
    """Turunkan kategori dari jawaban indikator sesuai aturan di rules YAML."""
    questions = cfg.get("questions") or []
    qids = [q["id"] for q in questions]
    missing = [q for q in qids if not str(answers.get(q) or "").strip()]
    if missing:
        raise DecisionInputError(
            [f"Jawaban diagnosis '{field}' belum lengkap: {', '.join(missing)}."]
        )

    scoring = cfg.get("scoring") or {}
    target = str(scoring.get("count_value", "yes")).strip().lower()
    hits = sum(1 for q in qids if str(answers.get(q)).strip().lower() == target)

    thresholds = sorted(
        scoring.get("thresholds") or [],
        key=lambda t: int(t.get("min_hits", 0)),
        reverse=True,
    )
    for th in thresholds:
        if hits >= int(th.get("min_hits", 0)):
            return str(th["result"]), hits, len(qids)

    raise DecisionInputError(
        [f"Aturan diagnosis '{field}' tidak menghasilkan kategori untuk {hits} indikator."]
    )


def diagnose(
    raw: dict[str, Any], rules: dict[str, Any]
) -> tuple[dict[str, str], list[dict[str, Any]]]:
    """Jalankan tahap diagnosis atas keempat komponen keputusan.

    Mengembalikan nilai komponen yang sudah teresolusi beserta jejak diagnosis.
    Komponen ber-`method: derive_from_questions` diturunkan dari jawaban lapangan;
    sisanya dinyatakan langsung oleh pengguna dan tetap dicatat di jejak agar
    terlihat mana yang hasil analisis dan mana yang penilaian manusia.
    """
    configs = rules.get("diagnosis") or {}
    all_answers = raw.get("diagnosis_answers") or {}

    resolved: dict[str, str] = {
        "region_context": str(raw.get("region_context") or "").strip(),
        "budget_level": str(raw.get("budget_level") or "").strip(),
    }
    trace: list[dict[str, Any]] = []
    errors: list[str] = []

    for field in DIAGNOSIS_COMPONENTS:
        cfg = configs.get(field) or {}
        label = cfg.get("label", field)
        answers = all_answers.get(field) or {}
        derivable = cfg.get("method") == "derive_from_questions"

        if derivable and answers:
            try:
                value, hits, total = _derive_from_questions(cfg, answers, field)
            except DecisionInputError as exc:
                errors.extend(exc.errors)
                continue
            resolved[field] = value
            trace.append(
                {
                    "step": "diagnosis",
                    "component": field,
                    "activity": label,
                    "method": "derived",
                    "rule_id": cfg.get("rule_id", f"DX-{field.upper()}"),
                    "detail": (
                        f"{hits} dari {total} indikator lapangan terpenuhi "
                        f"=> kategori '{value}'."
                    ),
                    "answers": {q["id"]: answers.get(q["id"]) for q in cfg.get("questions") or []},
                }
            )
            continue

        value = str(raw.get(field) or "").strip()
        resolved[field] = value
        note = cfg.get("note", "")
        detail = f"Nilai '{value}' dinyatakan langsung oleh pengguna."
        if derivable and not answers:
            detail = (
                f"Nilai '{value}' dinyatakan langsung; jawaban indikator tidak dikirim "
                "sehingga derivasi tidak dijalankan."
            )
        if note:
            detail = f"{detail} {note}"
        trace.append(
            {
                "step": "diagnosis",
                "component": field,
                "activity": label,
                "method": "declared",
                "rule_id": None,
                "detail": detail,
            }
        )

    if errors:
        raise DecisionInputError(errors)
    return resolved, trace


def evaluate(raw: dict[str, Any], rules: dict[str, Any] | None = None) -> dict[str, Any]:
    rules = rules or load_rules()

    # 0) Tahap Diagnosis: keempat komponen keputusan melewati lapis ini lebih dulu.
    resolved, diagnosis_trace = diagnose(raw, rules)

    errors = validate_input(resolved, rules)
    if errors:
        raise DecisionInputError(errors)

    snapshot = {key: str(resolved[key]).strip() for key in REQUIRED_FIELDS}
    trace: list[dict[str, Any]] = []

    barrier = _by_id(rules["barriers"], snapshot["priority_barrier"])

    # 1) Backbone mapping: barrier -> primary intervention logic.
    intervention_id = barrier["intervention_logic"]
    trace.append(
        {
            "step": "backbone_mapping",
            "rule_id": f"BB-{barrier['id']}",
            "detail": (
                f"Hambatan utama '{barrier['label']}' secara default mengarah ke "
                f"logika intervensi '{intervention_id}'."
            ),
        }
    )

    # 2) Rule eksplisit (refinement) mengalahkan default backbone.
    matched = _match_explicit(snapshot, rules)
    if matched:
        intervention_id = matched["then"]["intervention"]
        trace.append(
            {
                "step": "explicit_rule",
                "rule_id": matched["id"],
                "detail": matched["then"].get("note", ""),
            }
        )
    else:
        trace.append(
            {
                "step": "explicit_rule",
                "rule_id": None,
                "detail": "Tidak ada rule eksplisit (R-00x) yang cocok; memakai mapping backbone.",
            }
        )

    # 3) Supply override: supply lemah => supply/access intervention first.
    if snapshot["supply_context"] == "weak" and intervention_id != "access":
        intervention_id = "access"
        trace.append(
            {
                "step": "supply_override",
                "rule_id": "SO-WEAK",
                "detail": (
                    "Supply context lemah: intervensi akses/pasokan diprioritaskan "
                    "sebelum pendekatan lain (sesuai Decision Rules rule 3)."
                ),
            }
        )
    else:
        trace.append(
            {
                "step": "supply_override",
                "rule_id": None,
                "detail": "Supply tidak lemah; tidak ada override intervensi.",
            }
        )

    # 4) Feasibility adjustment: prioritas & kanal/kemitraan.
    feas = snapshot["institutional_feasibility"]
    priority = barrier["default_priority"]
    if feas == "low":
        priority = _shift_priority(priority, -1)
        detail = (
            "Feasibility rendah: prioritas turun 1 tingkat dan kanal/kemitraan "
            "dibatasi ke opsi berbiaya rendah."
        )
    elif feas == "medium":
        detail = "Feasibility sedang: prioritas tidak berubah."
    else:
        detail = "Feasibility tinggi: prioritas tidak berubah."
    trace.append({"step": "feasibility_adjustment", "rule_id": f"FA-{feas.upper()}", "detail": detail})

    # 5) Budget downgrade: anggaran rendah => prioritas turun 1 tingkat.
    budget = snapshot["budget_level"]
    if budget == "low":
        priority = _shift_priority(priority, -1)
        trace.append(
            {
                "step": "budget_downgrade",
                "rule_id": "BD-LOW",
                "detail": "Anggaran rendah: prioritas turun 1 tingkat.",
            }
        )
    else:
        trace.append(
            {
                "step": "budget_downgrade",
                "rule_id": None,
                "detail": "Anggaran tidak rendah; prioritas tetap.",
            }
        )

    # 6) Confidence scoring (deterministik, dapat diaudit).
    score = 0.5
    parts = ["basis 0.50"]
    if matched:
        score += 0.2
        parts.append("rule eksplisit +0.20")
    supply_delta = {"strong": 0.1, "moderate": 0.0, "weak": -0.15}[snapshot["supply_context"]]
    score += supply_delta
    parts.append(f"supply {snapshot['supply_context']} {supply_delta:+.2f}")
    feas_delta = {"high": 0.1, "medium": 0.0, "low": -0.1}[feas]
    score += feas_delta
    parts.append(f"feasibility {feas} {feas_delta:+.2f}")
    budget_delta = {"high": 0.1, "medium": 0.05, "low": -0.05}[budget]
    score += budget_delta
    parts.append(f"budget {budget} {budget_delta:+.2f}")
    confidence = round(_clamp_score(score), 2)
    trace.append(
        {
            "step": "confidence_scoring",
            "rule_id": "CS-v1",
            "detail": "Confidence = " + ", ".join(parts) + f" => {confidence:.2f}",
        }
    )

    intervention = rules["interventions"][intervention_id]
    channels = list(intervention["channels"])
    partnerships = list(intervention["partnerships"])
    if feas == "low":
        low_c = rules["low_feasibility_channels"]
        low_p = rules["low_feasibility_partnerships"]
        channels = [c for c in channels if c in low_c] or list(low_c)
        partnerships = [p for p in partnerships if p in low_p] or list(low_p)

    marcom = {
        "message_strategy": {
            "key_messages": intervention["key_messages"],
            "main_benefits": intervention["benefits"],
            "communicative_approach": intervention["approach"],
        },
        "channels": channels,
        "activations": intervention["activations"],
        "partnerships": partnerships,
        "priority_level": priority,
        "monitoring": rules["monitoring"],
    }

    return {
        "recommended_intervention": {
            "id": intervention_id,
            "label": intervention["label"],
            "approach": intervention["approach"],
            "behavioural_objective": barrier["behavioural_objective"],
        },
        "marcom": marcom,
        "confidence_score": confidence,
        "rule_version": rules["version"],
        "diagnosis_trace": diagnosis_trace,
        "diagnosis_answers": raw.get("diagnosis_answers") or {},
        "reasoning_trace": trace,
        "input_snapshot": snapshot,
    }