# Diagram Cara Kerja DSS GEMARIKAN

Versi: 1.0 (finalisasi developer, berbasis draft BA v0.1)
Diverifikasi terhadap: **DSS Gemarikan Decision Logic & Model.pdf** (slide 1–5)
Tipe model: **Rule-based decision engine** (ML open source hanya advisory, fase 2)
Owner teknis: Bagas (Full Stack Developer)

---

## 1. Ringkasan Cara Kerja

DSS GEMARIKAN menerima empat komponen keputusan (slide 2), mengevaluasinya dengan decision rules IF-THEN (slide 3), dan menghasilkan rekomendasi MarCom spesifik per wilayah & target (slide 5).

Model keputusan inti (slide 1):

```text
Target Group            (siapa yang dituju)
× Priority Barrier      (hambatan utama, 7-Tier Barrier)
× Supply Context        (apakah supply mendukung?)
× Institutional Feasibility (apakah intervensi bisa dijalankan?)
→ Intervention Selection
→ MarCom Recommendation
```

MVP **tidak memakai ML sebagai core**. `scikit-learn` hanya advisory di fase berikutnya bila data monitoring sudah terkumpul.

---

## 2. Business Process End-to-End

```mermaid
flowchart LR
  subgraph L1[Perencana Program]
    A1[Input konteks wilayah & sasaran]
    A2[Review rekomendasi]
    A3[Eksekusi intervensi]
    A4[Input hasil monitoring]
  end

  subgraph L2[DSS GEMARIKAN]
    B1[Diagnosis]
    B2[Decision Engine]
    B3[Intervention Selection]
    B4[Output Rekomendasi]
  end

  subgraph L3[Knowledge Base]
    C1[Rule Set YAML]
    C2[Intervention Library]
    C3[Monitoring Data]
  end

  A1 --> B1 --> B2 --> B3 --> B4 --> A2 --> A3 --> A4
  A4 --> C3
  C1 --> B2
  C2 --> B3
  C3 -.-> B1
  C3 -.-> C1
```

### Penjelasan Tahap (slide 1 & 5)

| Tahap | Fungsi | Output |
| --- | --- | --- |
| Input Data | Mengumpulkan 5 sumber data: konsumen, perilaku & konsumsi ikan, supply & akses, program & kegiatan, wilayah | Form input terstruktur |
| Diagnosis | Segmentasi & profil konsumen, identifikasi 7-Tier Barrier, analisis supply context, analisis institutional feasibility | Profil keputusan (4 komponen) |
| Decision Engine | Decision rules menerjemahkan kombinasi kondisi menjadi pilihan intervensi terbaik | Kandidat intervensi + alasan |
| Intervention Selection | Menentukan jenis intervensi, prioritas, channel, pesan kunci, aktivasi, partner | Intervensi terpilih |
| Output & Action | Rekomendasi spesifik per wilayah & target, rencana implementasi, monitoring & evaluasi | Kartu MarCom (6 komponen) |
| Learning Loop | Implementation → Measurement → Learning → Knowledge Base → Better Decision | Feedback untuk keputusan berikutnya (fase 2) |

### Komponen Output Wajib (slide 5)

| Komponen | Isi |
| --- | --- |
| Message Strategy | Pesan kunci, manfaat utama, pendekatan komunikatif |
| Channel | Digital, komunitas/tatap muka, sekolah/institusi, media tradisional |
| Activation | Demo masak/kelas gizi, konten edukatif, kampanye/challenge, event/festival, bundling/promosi |
| Partnership | Pemerintah daerah, sektor swasta/ritel, komunitas/influencer, institusi pendidikan, tenaga kesehatan |
| Priority Level | Tinggi / Sedang / Rendah |
| Monitoring & Measurement | Indikator keluaran, perubahan perilaku (pre-test–post-test), monitoring berkelanjutan |

---

## 3. Rule-Based Decision Flow

Rule engine deterministik dengan dua lapis logika:
- **Backbone** (slide 4): mapping `Dominant Barrier → Primary Intervention Logic`.
- **Refinement** (slide 3): rule IF-THEN eksplisit untuk kombinasi kondisi spesifik (R-001..R-003).

```mermaid
flowchart TD
  A[Start: input 4 komponen keputusan] --> B{Target Group valid?}
  B -- Tidak --> B1[Reject: minta data target]
  B -- Ya --> C{Priority Barrier known?}
  C -- Tidak --> C1[Ask: pilih 1 dari 7-Tier Barrier]
  C -- Ya --> D[Backbone: mapping barrier ke primary intervention logic]
  D --> E{Cocok dengan rule eksplisit R-00x?}
  E -- Ya --> F[Terapkan aksi rule tersebut]
  E -- Tidak --> G[Pakai mapping default per barrier]
  F --> H{Supply Context mendukung?}
  G --> H
  H -- Weak/Limited --> H1[Override: supply/access intervention first]
  H -- Strong/Moderate --> I{Institutional Feasibility?}
  H1 --> I
  I -- Low --> I1[Adjust: ganti partner/channel, turunkan intensitas]
  I -- Medium/High --> J{Budget fits?}
  I1 --> J
  J -- Tidak --> J1[Downgrade intensitas/prioritas]
  J -- Ya --> K[Recommend intervention]
  J1 --> K
  K --> L[Output 6 komponen MarCom]
  L --> M[Generate reasoning trace + confidence score]
```

### Backbone: Barrier → Intervention Logic (slide 4)

| # | Dominant Barrier | Primary Intervention Logic | Behavioural Objective | MarCom Approach |
| --- | --- | --- | --- | --- |
| 1 | Awareness & Knowledge | Education-Oriented | Meningkatkan pengetahuan & pemahaman manfaat ikan | Edukasi gizi, konten informatif, sekolah, layanan kesehatan, komunitas |
| 2 | Availability & Accessibility | Access/Distribution-Oriented | Ikan lebih tersedia & mudah diperoleh | Penguatan rantai pasok, cold chain, outlet, kerja sama pasar/retail |
| 3 | Affordability | Price/Value-Oriented | Ikan lebih terjangkau & bernilai ekonomis | Promosi harga, bundling, pasar murah, komunikasi nilai gizi & ekonomis |
| 4 | Ability to Prepare & Cook | Convenience-Oriented | Persiapan & konsumsi ikan dimudahkan | Produk siap masak, demo masak, resep praktis, meal solution |
| 5 | Taste Preference | Product Experience & Culinary-Oriented | Preferensi & pengalaman rasa meningkat | Festival ikan, lomba masak, kolaborasi chef, inovasi olahan |
| 6 | Habit & Experience | Social & Cultural-Oriented | Norma sosial & budaya makan ikan terbentuk | Kampanye tokoh, role model keluarga, budaya lokal, makan bersama |
| 7 | Belief & Perceived Benefit | Lifestyle/Relevance-Oriented | Ikan relevan dengan gaya hidup sasaran | Storytelling, aspirational content, komunitas hobi, healthy lifestyle campaign |

### Rules sebagai Data (slide 3) — disimpan di YAML, bukan hardcode

```yaml
rules_version: "1.0"
rules:
  - rule_id: R-001
    condition:
      target_group: urban_young_adults
      priority_barrier: affordability
      supply_context: strong
      institutional_feasibility: high
    action:
      intervention_type: price_oriented
      message_strategy: promosi harga / value offering ikan terjangkau
      channel: [digital]
      activation: [konten_pendek, social_media_challenge, kolaborasi_influencer]
      partnership: [penyedia_produk_ikan_terjangkau]
      priority_level: tinggi
      monitoring_indicator: engagement_rate
      confidence_score: 0.80

  - rule_id: R-002
    condition:
      target_group: young_families_with_children
      priority_barrier: awareness_knowledge
      supply_context: moderate
      institutional_feasibility: high
    action:
      intervention_type: education_oriented
      message_strategy: edukasi manfaat gizi ikan untuk anak & keluarga
      channel: [komunitas, sekolah, layanan_kesehatan, digital]
      activation: [demo_masak, kelas_gizi, konten_edukatif_interaktif]
      partnership: [sekolah, posyandu, tenaga_kesehatan]
      priority_level: tinggi
      monitoring_indicator: pengetahuan_pre_post_test
      confidence_score: 0.80

  - rule_id: R-003
    condition:
      target_group: lower_income_urban_households
      priority_barrier: affordability
      supply_context: weak
      institutional_feasibility: [medium, high]
    action:
      intervention_type: supply_access_first
      message_strategy: komunikasi harga/value SETELAH akses membaik
      channel: [komunitas, pasar_lokal]
      activation: [kerja_sama_pasar_lokal, bundling_program, bantuan_harga]
      partnership: [pasar_lokal, partnership_sektor_lain]
      priority_level: tinggi
      monitoring_indicator: ketersediaan_harga_pasar
      confidence_score: 0.75
```

Enum input (slide 2): `supply_context` = strong | moderate | weak; `institutional_feasibility` = high | medium | low.

---

## 4. Embedding Rule Engine di Business Process

Rule engine **bukan proses terpisah**, ia ditanamkan di tahap **Decision Engine** dan **Intervention Selection**.

```mermaid
flowchart LR
  subgraph BP[Business Process]
    P1[Input] --> P2[Diagnosis] --> P3[Decision Engine] --> P4[Intervention Selection] --> P5[Output Rekomendasi] --> P6[Implementasi] --> P7[Monitoring & Evaluasi]
  end

  subgraph RE[Rule Engine - embedded]
    R1[Normalize input ke enum] --> R2[Load rule set YAML] --> R3[Evaluate IF-THEN conditions] --> R4[Filter supply & feasibility] --> R5[Prioritas & budget filter] --> R6[Generate reasoning trace]
  end

  P2 --> R1
  R3 --> P3
  R5 --> P4
  R6 --> P5
  P7 -.-> KB[(Knowledge Base)]
  KB -.-> R2
```

### Titik Embedding

| Tahap Bisnis | Embedding? | Peran Rule Engine |
| --- | --- | --- |
| Input | Tidak | Form mengumpulkan 4 komponen + budget |
| Diagnosis | Parsial | Normalisasi input bebas menjadi enum variabel keputusan |
| Decision Engine | **Ya (utama)** | Evaluasi rule IF-THEN + mapping barrier → intervensi |
| Intervention Selection | **Ya** | Override supply/access, filter feasibility, prioritas, penyesuaian budget |
| Output Rekomendasi | Parsial | Menempelkan `reasoning_trace` & `confidence_score` |
| Implementasi | Tidak | Aksi user di lapangan |
| Monitoring | Tidak langsung | Data monitoring memperkaya knowledge base (learning loop, fase 2) |

---

## 5. Tech Stack System

### Arsitektur Sistem

```mermaid
flowchart TB
  U[Web UI<br/>React SPA] -->|REST JSON| API[Backend API<br/>FastAPI]
  API --> RE[Rule Engine<br/>Python module custom]
  RE -->|load rules versioned| RULES[(Rules YAML<br/>v1, v2, ...)]
  API --> DB[(PostgreSQL<br/>decision log, audit, monitoring)]
  ADMIN[Rule Admin] -->|update rule tanpa deploy ulang| RULES
  DB -.->|data monitoring fase 2| ML[Advisory ML<br/>scikit-learn - opsional]
  ML -.-> API
```

### Pilihan Stack

| Layer | Pilihan | Alasan |
| --- | --- | --- |
| Frontend | React SPA (HTML/CSS/JS) | Input wizard 4 langkah + kartu rekomendasi; ringan |
| Backend API | Python + FastAPI | Validasi Pydantic, OpenAPI otomatis untuk QA, async |
| Rule Engine | Module Python custom (bukan framework berat) | Rule IF-THEN deterministik, transparan, mudah di-test |
| Rules / Knowledge Base | YAML versioned + PostgreSQL | Syarat BA: rules sebagai data, update tanpa redeploy |
| Database | PostgreSQL | Decision log, audit log, data monitoring |
| ML Advisory | scikit-learn (fase 2, opsional) | Hanya bila data monitoring intervensi→outcome sudah cukup |
| Testing | pytest + httpx | Unit test engine per rule, integration test API |

### Kontrak API (draft)

```text
POST /api/v1/recommendation
Request : { target_group, priority_barrier, supply_context,
            institutional_feasibility, budget_level? }
Response: { recommended_intervention:
              { intervention_type, message_strategy, channel[],
                activation[], partnership[], priority_level,
                monitoring_indicator },
            reasoning_trace[], confidence_score }
```

Catatan: `budget_level` opsional sampai definisi operasional budget dikunci BA.

### Struktur Folder (rencana)

```text
gemarikan-dss/
├─ backend/
│  ├─ app/
│  │  ├─ main.py
│  │  ├─ api/v1/recommendation.py
│  │  ├─ engine/ (models.py, evaluator.py, trace.py)
│  │  ├─ rules/v1/rules.yaml
│  │  └─ db/ (models.py, audit.py)
│  ├─ tests/ (test_rules.py, test_api.py)
│  └─ requirements.txt
└─ frontend/ (React SPA)
```

---

## 6. Catatan untuk Tim

- QA: seluruh alur di atas deterministik → test case bisa diturunkan langsung dari tabel barrier (7 kasus backbone) + 3 rule eksplisit + edge case supply weak / feasibility low.
- UI/UX: 4 komponen keputusan = 4 langkah wizard; 6 komponen output = kartu rekomendasi.
- BA: blocker tersisa = definisi operasional `budget_level` dan kelengkapan intervention library; keduanya tidak menghalangi skeleton backend.