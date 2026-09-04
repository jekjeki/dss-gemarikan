# Diagram Cara Kerja DSS GEMARIKAN (QA-Annotated)

Versi: 1.0 QA review  
Tipe: QA checklist + ringkasan arsitektur  
Basis: `docs/diagram-cara-kerja-dss-gemarikan.md`, dokumen user slide 1–5  
Owner review: Sinta (QA Tester)

> Catatan QA: file ini **bukan pengganti** file developer. File ini dibuat untuk memperjelas apa yang bisa diuji, apa yang belum bisa diuji, dan apa yang masih menjadi blocker.

---

## 1. Ringkasan Model Keputusan

DSS GEMARIKAN MVP adalah **rule-based decision engine**, bukan ML.

Formula inti:

```text
Target Group
× Priority Barrier
× Supply Context
× Institutional Feasibility
→ Decision Engine
→ Intervention Selection
→ MarCom Recommendation
```

Output wajib:

1. Message Strategy
2. Channel
3. Activation
4. Partnership
5. Priority Level
6. Monitoring & Measurement

Output teknis wajib untuk QA:

1. `reasoning_trace`
2. `confidence_score`
3. `rule_version`
4. `input_snapshot`
5. `recommended_intervention`

---

## 2. Business Process End-to-End

```mermaid
flowchart LR
  A[Perencana Program] --> B[Input Konteks Wilayah & Sasaran]
  B --> C[DSS Diagnosis]
  C --> D[DSS Decision Engine<br/>Rule-Based IF-THEN]
  D --> E[Intervention Selection]
  E --> F[Output Rekomendasi MarCom]
  F --> G[Review & Eksekusi]
  G --> H[Monitoring & Measurement]
  H --> I[Knowledge Base]
  I -.-> C
  I -.-> D
```

### Posisi Rule-Based Engine dalam Business Process

Rule engine di-embed **setelah diagnosis** dan **sebelum intervention selection**.

Alur yang benar:

```text
Input Data
→ Diagnosis
→ Decision Engine / Rule Engine
→ Intervention Selection
→ Output Rekomendasi
→ Monitoring
→ Knowledge Base
```

Rule engine **tidak** berada di frontend, dan **tidak** boleh hardcoded di UI.

---

## 3. Rule-Based Decision Flow

```mermaid
flowchart TD
  A[Start: Input 4 komponen] --> B{Input valid?}
  B -- Tidak --> X1[Reject: minta data target]
  B -- Tidak --> X2[Reject: barrier tidak valid]
  B -- Tidak --> X3[Reject: supply context tidak valid]
  B -- Tidak --> X4[Reject: feasibility tidak valid]
  B -- Ya --> C[Backbone: mapping barrier ke primary intervention logic]
  C --> D{Cocok rule eksplisit?}
  D -- Ya --> E[Terapkan aksi rule]
  D -- Tidak --> F[Pakai default barrier logic]
  E --> G{Supply weak/limited?}
  F --> G
  G -- Ya --> H[Override: supply/access intervention first]
  G -- Tidak --> I{Feasibility low?}
  H --> I
  I -- Ya --> J[Adjust: partner/channel/intensity]
  I -- Tidak --> K{Budget fit?}
  J --> K
  K -- Tidak --> L[Downgrade intensity/priority]
  K -- Ya --> M[Recommend intervention]
  L --> M
  M --> N[Output 6 komponen]
  N --> O[Generate reasoning_trace + confidence_score]
```

---

## 4. Tech Stack System (Usulan QA)

Stack final adalah keputusan developer, tetapi dari QA stack harus memenuhi syarat:

1. Rule engine bisa diuji deterministik.
2. Rule disimpan sebagai data, bukan hardcoded.
3. API mengembalikan `reasoning_trace` dan `confidence_score`.
4. Bisa di-log untuk audit dan learning loop.

| Layer | Usulan | QA Concern |
| --- | --- | --- |
| Frontend | Web app, misalnya Next.js/React | Harus menampilkan alasan keputusan, bukan hanya hasil |
| API | FastAPI | Validasi input, response schema, error message jelas |
| Rule Engine | Python custom rule evaluator | Deterministik, versioned, mudah unit test |
| Rule Storage | YAML/JSON + versioning | Tidak hardcode; bisa audit perubahan rule |
| Database | PostgreSQL | Menyimpan input, output, rule version, feedback monitoring |
| Logging | Structured JSON log | Traceable per request |
| Auth | JWT/OAuth bila multi-user | Role-based access untuk perencana vs admin |
| Testing | pytest, API contract test | Wajib ada positive/negative/edge test |
| Deployment | Docker | Environment harus reproducible |
| ML Advisory | scikit-learn, fase 2 | Jangan masuk core MVP |

---

## 5. Acceptance Criteria Minimal

### AC-01: Input Validasi

Diberikan input rekomendasi, ketika salah satu field wajib kosong/tidak valid, maka sistem menolak dengan error jelas dan tidak menghasilkan rekomendasi.

Field wajib minimal:

- `target_group`
- `priority_barrier`
- `supply_context`
- `institutional_feasibility`
- `region_context`
- `budget_level`

### AC-02: Backbone Mapping

Diberikan `priority_barrier` valid, ketika tidak ada rule eksplisit yang cocok, maka sistem tetap menghasilkan default intervention logic sesuai barrier.

### AC-03: Rule Refinement

Diberikan kombinasi kondisi spesifik, ketika rule eksplisit cocok, maka aksi rule tersebut mengalahkan default mapping.

### AC-04: Supply Override

Diberikan `supply_context` weak/limited, ketika barrier utama bukan availability, maka sistem tetap memprioritaskan supply/access intervention.

### AC-05: Feasibility Adjustment

Diberikan `institutional_feasibility` low, ketika rekomendasi awal butuh partner/institusi tertentu, maka sistem menyesuaikan channel/partner/intensitas.

### AC-06: Budget Downgrade

Diberikan budget tidak mencukupi, ketika rekomendasi awal terlalu intensif, maka sistem menurunkan prioritas/intensitas, bukan menghilangkan output.

### AC-07: Output Lengkap

Diberikan input valid, ketika rekomendasi berhasil, maka output berisi 6 komponen MarCom.

### AC-08: Reasoning Trace

Diberikan rekomendasi apa pun, ketika sistem menghasilkan output, maka output berisi:

- rule ID yang dievaluasi
- rule yang terpicu
- alasan singkat
- kondisi input yang digunakan
- versi rule

### AC-09: Confidence Score

Diberikan rekomendasi apa pun, ketika sistem menghasilkan output, maka output berisi `confidence_score`.

Catatan QA: formula confidence belum bisa diuji karena belum ada definisi.

### AC-10: Deterministic

Diberikan input yang sama dan rule version yang sama, ketika API dipanggil berulang, maka output harus sama.

---

## 6. Test Cases QA

### Positive Test

| ID | Skenario | Input | Expected |
| --- | --- | --- | --- |
| P-01 | Semua input valid, supply kuat, feasibility tinggi, budget cukup | 4 komponen lengkap | Rekomendasi 6 komponen + trace + confidence |
| P-02 | Barrier awareness | Target ibu rumah tangga, awareness barrier | Education-oriented intervention |
| P-03 | Barrier affordability | Supply kuat, budget terbatas | Price/value oriented, intensitas disesuaikan |
| P-04 | Rule eksplisit cocok | Kombinasi spesifik R-00x | Aksi rule eksplisit, bukan default |
| P-05 | Learning loop data tersedia | Monitoring input | Log tersimpan untuk fase 2 |

### Negative Test

| ID | Skenario | Input | Expected |
| --- | --- | --- | --- |
| N-01 | Target group kosong | `target_group=null` | 422 validation error |
| N-02 | Barrier tidak valid | `priority_barrier=unknown` | Error, minta pilih 1 dari 7 tier |
| N-03 | Supply context tidak valid | enum salah | Error validasi |
| N-04 | Feasibility tidak valid | enum salah | Error validasi |
| N-05 | Budget tidak valid | angka negatif/string tidak jelas | Error validasi |
| N-06 | Rule version tidak ditemukan | request rule lama | Error atau fallback jelas |
| N-07 | Payload terlalu besar | input > limit | 413/422 sesuai kebijakan |

### Edge Case

| ID | Skenario | Input | Expected |
| --- | --- | --- | --- |
| E-01 | Barrier awareness tapi supply weak | awareness + weak supply | Supply override tetap jalan |
| E-02 | Barrier availability tapi feasibility low | availability + low feasibility | Ganti channel/partner, turunkan intensitas |
| E-03 | Multiple rules match | dua rule cocok | Ada prioritas rule yang jelas |
| E-04 | Rule conflict | default vs explicit bertentangan | Explicit menang, trace menjelaskan |
| E-05 | Budget sangat rendah | budget minimum | Rekomendasi tetap ada, intensitas rendah |
| E-06 | Data monitoring kosong | fase awal | Engine tetap jalan, confidence rendah |
| E-07 | Unicode/special char | nama wilayah/target aneh | Tidak crash, sanitasi input |
| E-08 | Duplicate request | input sama berulang | Deterministic, idempotent output |

### Security & Performance Basic

| ID | Skenario | Expected |
| --- | --- | --- |
| S-01 | SQL injection pada field string | Input ditolak/disanitize |
| S-02 | XSS pada input teks | Output tidak menyimpan script aktif |
| S-03 | Unauthorized access | Endpoint butuh auth/role sesuai desain |
| S-04 | Rate limit | Tidak DoS oleh satu user |
| S-05 | Response time normal | API rekomendasi < 2 detik untuk payload wajar |
| S-06 | Logging tidak bocor data sensitif | Tidak log password/token/PII berlebihan |

---

## 7. Gap yang Masih Menjadi Blocker QA

QA belum bisa membuat test case final karena hal berikut belum operasional:

1. **Daftar enum input belum final**
   - `target_group`
   - `priority_barrier`
   - `supply_context`
   - `institutional_feasibility`
   - `budget_level`

2. **Rule eksplisit belum lengkap**
   - R-001, R-002, R-003 perlu condition/action yang bisa diuji.
   - Perlu prioritas jika beberapa rule cocok.

3. **Bobot/skor/threshold belum ada**
   - Bagaimana menentukan `confidence_score`?
   - Apakah skor per kriteria?
   - Berapa threshold rekomendasi tinggi/sedang/rendah?

4. **Budget belum didefinisikan**
   - Level apa saja?
   - Range nominal?
   - Mapping ke intensitas?
   - Siapa yang menentukan pusat/daerah?

5. **Consumer typology belum final**
   - Segmentasi konsumen apa yang menjadi input?
   - Apakah persona, household type, atau barrier cluster?

6. **Intervention library belum final**
   - Aktivitas apa saja yang valid?
   - Channel apa saja yang valid?
   - Partnership apa saja yang valid?

7. **Response schema belum final**
   - Perlu JSON contract untuk QA dan frontend.

---

## 8. Contoh Kontrak API yang Diinginkan QA

Endpoint:

```text
POST /api/v1/recommendation
```

Request contoh:

```json
{
  "target_group": "ibu_rumah_tangga",
  "priority_barrier": "affordability",
  "supply_context": "strong",
  "institutional_feasibility": "medium",
  "region_context": "cirebon",
  "budget_level": "limited"
}
```

Response minimal:

```json
{
  "recommended_intervention": {
    "message_strategy": "string",
    "channel": ["string"],
    "activation": ["string"],
    "partnership": ["string"],
    "priority_level": "tinggi|sedang|rendah",
    "monitoring": ["string"]
  },
  "reasoning_trace": {
    "matched_rules": ["R-00x"],
    "evaluated_conditions": {
      "target_group": "string",
      "priority_barrier": "string",
      "supply_context": "string",
      "institutional_feasibility": "string",
      "budget_level": "string"
    },
    "override_applied": "none|supply|feasibility|budget",
    "rule_version": "string"
  },
  "confidence_score": 0.0,
  "input_snapshot": {},
  "generated_at": "ISO-8601"
}
```

---

## 9. QA Readiness Checklist

| Item | Status |
| --- | --- |
| Business process jelas | PASS |
| Posisi rule engine jelas | PASS |
| Big picture rule-based jelas | PASS |
| Output 6 komponen jelas | PASS |
| Tech stack usulan jelas | PASS |
| Enum input final | FAIL |
| Rule YAML/JSON final | FAIL |
| Threshold/bobot final | FAIL |
| Budget mapping final | FAIL |
| API schema final | FAIL |
| Bisa mulai unit test engine | FAIL |
| Bisa mulai integration test API | FAIL |
| Bisa mulai UI acceptance test | FAIL |

---

## 10. Rekomendasi QA

1. Jangan mulai coding engine penuh sebelum rule YAML/JSON final.
2. Buat skeleton API dengan response schema lebih dulu.
3. Buat fixture test case untuk 7 tier barrier.
4. Buat 10–20 rule test case sebelum implementasi kompleks.
5. Tampilkan `reasoning_trace` di UI sejak awal.
6. Simpan semua request/response untuk audit dan learning loop.
7. Tunda ML advisory sampai data monitoring minimal 3 siklus.