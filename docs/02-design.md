# 02 — UI/UX Design: DSS GEMARIKAN
Doc: 02-design.md · Versi: 2.0 · Pemilik: Raka (Senior Product Designer)
Sumber: `docs/01-requirements.md` (BA) + 5 gambar arsitektur DSS (Decision Logic & Model, Komponen Keputusan, Decision Rules, Barrier→Intervention, Output & Learning Loop).

> Catatan konteks: DSS GEMARIKAN bukan aplikasi CRUD biasa. Inti produk adalah **pipeline keputusan**:
> `INPUT DATA → DIAGNOSIS → DECISION ENGINE (IF–THEN rules) → INTERVENTION SELECTION → OUTPUT & ACTION (MarCom Recommendation) → LEARNING LOOP`.
> Desain UI harus membuat alur ini terlihat, terlacak, dan dapat diaudit oleh pengguna.

---

## 1. Information Architecture (IA)

```
GEMARIKAN DSS
├── Auth
│   └── Login / SSO  (RBAC: Admin, Petugas Input, Analis/Validator, Pimpinan/Pengambil Keputusan)
├── 1. Dashboard (Pimpinan/Analis)
│   ├── KPI ringkasan wilayah (status data, # rekomendasi, # aktif, # perlu validasi)
│   ├── Pipeline status (5 tahap DSS per wilayah)
│   ├── Rekomendasi prioritas tertinggi
│   └── Mini-chart tren konsumsi & cakupan intervensi
├── 2. Input Data (Petugas Input)
│   ├── Form manual per kategori: Data Konsumen | Perilaku & Konsumsi | Supply & Akses | Program & Kegiatan | Data Wilayah
│   ├── Import CSV/Excel (template + mapping kolom)
│   └── Daftar entri + status validasi (draft/tervalidasi/rejected)
├── 3. Diagnosis (Analis)
│   ├── Step 1 Target Group (segmentasi)
│   ├── Step 2 Priority Barrier (7-Tier)
│   ├── Step 3 Supply Context (Strong/Moderate/Weak)
│   └── Step 4 Institutional Feasibility (High/Medium/Low)
├── 4. Rekomendasi / Decision Engine (Analis → Pimpinan)
│   ├── Rule aktif (IF–THEN) + trace dasar aturan
│   ├── Output MarCom Recommendation (6 kolom)
│   └── Aksi: setujui / tolak / minta revisi / ekspor
├── 5. Monitoring & Learning Loop (Analis)
│   ├── Pre-test/Post-test & indikator keluaran
│   ├── Insight & best practice (Knowledge Base)
│   └── Feedback ke Better Decision
├── 6. Laporan (Pimpinan)
│   ├── Laporan rekomendasi per wilayah/periode/komoditas
│   └── Ekspor PDF/Excel
└── 7. Admin (Admin)
    ├── Master data (wilayah, komoditas, target group, barrier)
    ├── User & Role (RBAC)
    ├── Decision Rules Management (kelola tabel IF–THEN)
    └── Audit Log
```

Prinsip IA: (a) satu objek kerja = **Rekomendasi** yang lahir dari pipeline; (b) status data & status rekomendasi selalu terlihat; (c) filter global `wilayah / periode / komoditas` konsisten di semua layar kerja.

---

## 2. User Flow Utama

### Flow A — Alur inti (Petugas Input → Rekomendasi → Aksi)
1. Petugas Login → Dashboard (lihat wilayah yang butuh data).
2. Input Data: isi form / import CSV → status `DRAFT`.
3. Analis/Validator: tinjau → `VALIDATED` atau `REJECTED` (dengan alasan).
4. Analis: jalankan Diagnosis (isi 4 komponen) → sistem simpan profil keputusan.
5. Decision Engine: evaluasi Decision Rules (IF–THEN) → hasilkan Rekomendasi + trace rule.
6. Pimpinan: buka Rekomendasi → tinjau dasar aturan + data pendukung → `SETUJU`/`REVISI`/`TOLAK`.
7. Aksi: ekspor rencana MarCom / buat task monitoring → masuk Learning Loop.
8. Monitoring: catat pre/post-test → insight → Knowledge Base → memperbaiki rule berikutnya.

### Flow B — RBAC & validasi
- Peran menentukan layar & aksi (lihat matriks akses §7).
- Data `DRAFT` tidak bisa masuk Diagnosis; `REJECTED` kembali ke Petugas dengan catatan.

### Flow C — Learning Loop (pembeda produk)
- Setiap Rekomendasi punya `outcome` (berhasil/belum) → menjadi input bobot rule berikutnya.

---

## 3. Wireframe (ASCII) per Layar

### 3.1 Login
```
+----------------------------------------------------------+
|            [logo] GEMARIKAN · DSS Konsumsi Ikan          |
|            Decision Support System — MarCom Intervensi   |
|                                                          |
|        +-----------------------------+                   |
|        | Email kerja                 |                   |
|        | [________________________]  |                   |
|        | Kata sandi                  |                   |
|        | [________________________]  |                   |
|        | [Lupa sandi?]               |                   |
|        | [   Masuk (primary)   ]     |                   |
|        +-----------------------------+                   |
|   Akses terbatas (RBAC). Hubungi admin bila belum punya. |
+----------------------------------------------------------+
```

### 3.2 Dashboard
```
+----------------------------------------------------------+
| GEMARIKAN | Dashboard  Input  Diagnosis  Rekomendasi ... | [Raka ▾]
+----------------------------------------------------------+
| Filter: [Wilayah ▾][Periode ▾][Komoditas ▾]  [Terapkan]  |
+----------------------------------------------------------+
| [KPI] Wilayah aktif 128  [KPI] Perlu validasi 14         |
| [KPI] Rekomendasi aktif 36 [KPI] Intervensi on-track 22  |
+----------------------------------------------------------+
| PIPELINE STATUS (per wilayah terpilih)                   |
|  [1 Input]→[2 Validasi]→[3 Diagnosis]→[4 Engine]→[5 Aksi]|
|  Jawa Barat   ●●●●○   DKI Jakarta ●●●●●   NTT ●○○○○      |
+----------------------------------------------------------+
| REKOMENDASI PRIORITAS (Tinggi)                           |
|  #R-1042 | Urban Young Adults | Affordability | Price…   |
|  #R-1039 | Young Families      | Knowledge     | Edu…    |
+----------------------------------------------------------+
| [mini bar chart: tren konsumsi ikan 6 bln]               |
+----------------------------------------------------------+
```

### 3.3 Input Data (dengan state validasi)
```
+----------------------------------------------------------+
| Input Data — Kategori: [Perilaku & Konsumsi Ikan ▾]      |
+----------------------------------------------------------+
| *Wilayah   [▾]      *Periode [▾]     Komoditas [▾]       |
| *Frekuensi makan ikan /minggu  [ 2 ]   (1–7)             |
|  Jenis ikan dominan [▾]                                  |
|  Alasan jarang makan [▾] (→ usulan barrier)              |
|  Catatan [________________________]                      |
|                                                          |
|  ⚠ "Frekuensi" harus angka 1–7.                          |
|  [Simpan draft]  [Kirim untuk validasi]  [Import CSV]    |
+----------------------------------------------------------+
| ENTRI TERBARU                                            |
|  ID      | Kategori | Status        | Aksi               |
|  D-8812  | Perilaku | ● DRAFT       | sunting            |
|  D-8809  | Supply   | ● VALIDATED   | lihat              |
|  D-8801  | Konsumen | ● REJECTED    | perbaiki           |
+----------------------------------------------------------+
```

### 3.4 Diagnosis (4 komponen)
```
+----------------------------------------------------------+
| Diagnosis — wilayah: Jawa Barat                          |
| (1) Target  (2) Barrier  (3) Supply  (4) Feasibility     |
+----------------------------------------------------------+
| STEP 1 · TARGET GROUP                                    |
|  ○ Urban Young Adults  ● Young Families  ○ Coastal …     |
| STEP 2 · PRIORITY BARRIER (7-Tier)                       |
|  1 Awareness  2 Availability  3 Affordability  4 Prepare |
|  5 Taste  6 Habit  7 Belief   → terpilih: 3 Affordability|
| STEP 3 · SUPPLY CONTEXT                                  |
|  ● Strong/Supportive  ○ Moderate  ○ Weak/Limited         |
| STEP 4 · INSTITUTIONAL FEASIBILITY                       |
|  ● High  ○ Medium  ○ Low                                 |
|                                                          |
|  [← Kembali]            [Jalankan Decision Engine →]     |
+----------------------------------------------------------+
```

### 3.5 Rekomendasi / Decision Engine
```
+----------------------------------------------------------+
| Rekomendasi #R-1042 — Jawa Barat · Young Families        |
+----------------------------------------------------------+
| RULE AKTIF (IF–THEN) — dasar keputusan                   |
|  IF Target=Young Families AND Barrier=Limited Knowledge  |
|     AND Supply=Adequate AND Feasibility=High             |
|  THEN → EDUCATION-ORIENTED INTERVENTION  (Rule #2)       |
|  [Lihat data pendukung]  [Kenapa rule ini? ▾]            |
+----------------------------------------------------------+
| OUTPUT · MARCOM RECOMMENDATION (6 kolom)                 |
|  Message strategy | Channel | Activation | Partnership |  |
|  Priority: TINGGI | Monitoring: pre/post-test            |
+----------------------------------------------------------+
|  [✓ Setujui]  [↻ Minta revisi]  [✕ Tolak]  [⤓ Ekspor]    |
+----------------------------------------------------------+
```

### 3.6 Detail Rekomendasi (Output 6 kolom)
```
+----------------------------------------------------------+
| #R-1042 · Detail Intervensi                              |
+----------------------------------------------------------+
| MESSAGE STRATEGY   : pesan kunci, manfaat, pendekatan    |
| CHANNEL            : digital, komunitas, sekolah, trad.  |
| ACTIVATION         : demo masak, kelas gizi, challenge   |
| PARTNERSHIP        : pemda, ritel, influencer, nakes     |
| PRIORITY LEVEL     : ● TINGGI                            |
| MONITORING         : indikator keluaran, pre/post-test   |
+----------------------------------------------------------+
| DATA PENDUKUNG (chart barrier + supply)                  |
| RIWAYAT: dibuat 12 Okt · disetujui — · outcome: —        |
+----------------------------------------------------------+
```

### 3.7 Monitoring & Learning Loop
```
+----------------------------------------------------------+
| Learning Loop — #R-1042                                  |
| [1 Implement]→[2 Measure]→[3 Learn]→[4 KB]→[5 Better]   |
+----------------------------------------------------------+
| Pre-test  : 41%  Post-test: 63%  Δ +22%  ● on-track      |
| Indikator : jangkauan 80%, frekuensi naik                |
| Insight   : "demo masak di sekolah paling efektif"       |
| [Simpan ke Knowledge Base]  [Tandai best practice]       |
+----------------------------------------------------------+
```

### 3.8 Laporan
```
+----------------------------------------------------------+
| Laporan — filter wilayah/periode/komoditas               |
| [Ekspor PDF] [Ekspor Excel]                              |
+----------------------------------------------------------+
| Ringkasan: 36 rekomendasi, 22 on-track, 8 perlu tindak   |
| Tabel: ID | wilayah | target | barrier | intervensi | st |
+----------------------------------------------------------+
```

### 3.9 Admin (Rules + Audit)
```
+----------------------------------------------------------+
| Admin · [Master Data][User & Role][Decision Rules][Audit]|
+----------------------------------------------------------+
| DECISION RULES (IF–THEN)                                 |
|  #1  UYA + Affordability + Strong + High → Price         |
|  #2  YoungFam + Knowledge + Adequate + High → Education  |
|  #3  LowInc + Affordability + Weak + Med/High → Supply   |
|  [Tambah rule] [Nonaktifkan] [Riwayat perubahan]         |
+----------------------------------------------------------+
| AUDIT LOG                                                |
|  waktu | user | aksi | objek | IP                         |
+----------------------------------------------------------+
```

---

## 4. Design Token

### 4.1 Warna (kontras diuji AA)
| Token | Hex | Pakai | Kontras teks |
|---|---|---|---|
| `--color-navy-900` | `#0B2447` | topbar, judul besar, footer | putih 15:1 ✓ |
| `--color-navy-700` | `#14315C` | header tabel, panel gelap | putih 11:1 ✓ |
| `--color-primary` | `#1E5FA8` | tombol, link, fokus | putih 5.9:1 ✓ |
| `--color-primary-bg` | `#E7F0FB` | info badge bg | teks #1E5FA8 6.2:1 ✓ |
| `--color-accent` | `#0F7A78` | highlight Decision Engine | putih 5.3:1 ✓ |
| `--color-ink-900` | `#1A2433` | teks utama | bg #F4F7FB 13:1 ✓ |
| `--color-ink-600` | `#516073` | teks sekunder | 5.3:1 ✓ |
| `--color-ink-400` | `#7A8798` | placeholder/ikon | 4.6:1 ✓ |
| `--color-bg` | `#F4F7FB` | latar halaman | — |
| `--color-surface` | `#FFFFFF` | kartu | — |
| `--color-line` | `#D9E2EC` | border | — |
| `--color-success` | `#1B7A43` | VALIDATED/on-track | bg #E3F3EA 5.0:1 ✓ |
| `--color-warning` | `#8A6100` | DRAFT/perlu revisi | bg #FFF4E0 5.6:1 ✓ |
| `--color-danger` | `#B3261E` | REJECTED/error | bg #FDECEA 6.0:1 ✓ |

Semantik status: `DRAFT`=warning, `VALIDATED`=success, `REJECTED`=danger, `PENDING`=info, `TINGGI`=danger-text, `SEDANG`=warning, `RENDAH`=muted.

### 4.2 Tipografi
- Font: `system-ui, -apple-system, "Segoe UI", Roboto, Inter, sans-serif`.
- Skala: 12 (caption) · 14 (body-sm) · 16 (body) · 20 (h4) · 24 (h3) · 32 (h1) · 40 (display).
- Line-height: body 1.5, judul 1.2. Weight: 400/600/700.
- Angka KPI: tabular-nums, weight 700.

### 4.3 Spacing (skala 4pt)
`--s1:4px --s2:8px --s3:12px --s4:16px --s5:24px --s6:32px --s7:48px --s8:64px`

### 4.4 Radius & Elevasi
- Radius: `--r-sm:8px --r-md:12px --r-lg:16px --r-pill:999px`
- Shadow: `--shadow-1:0 1px 2px rgba(11,36,71,.08)` (kartu), `--shadow-2:0 6px 18px rgba(11,36,71,.12)` (popover/modal).

### 4.5 Motion & Target
- Durasi 150–200ms, `ease-out`. Hormati `prefers-reduced-motion`.
- Target sentuh min 44×44px; gap antar kontrol ≥ 8px.

---

## 5. Daftar Komponen

| Komponen | Deskripsi | Varian/State |
|---|---|---|
| `Topbar` | brand + nav utama + user menu | sticky, role-aware |
| `SideNav` | modul (Dashboard…Admin) | active, collapsed (mobile) |
| `FilterBar` | wilayah/periode/komoditas | default, applied |
| `KpiCard` | angka + label + delta | neutral/success/warning |
| `PipelineStepper` | 5 tahap DSS | done/active/todo per wilayah |
| `StatusBadge` | status data/rekomendasi | draft/validated/rejected/pending |
| `PriorityBadge` | tinggi/sedang/rendah | danger/warning/muted |
| `RuleCard` | IF–THEN + trace | aktif, nonaktif, hover-detail |
| `DiagnosisStep` | input 4 komponen | selected, error |
| `FormField` | label+input+hint+error | default/focus/error/disabled |
| `DataTable` | daftar entri/laporan | sortable, empty, loading |
| `Modal` | konfirmasi/revisi | open, focus-trap |
| `Toast` | notifikasi aksi | success/error/info |
| `EmptyState` | belum ada data | ilustrasi + CTA |
| `Skeleton` | placeholder loading | shimmer |
| `ErrorState` | gagal muat/aksi | retry |
| `Button` | primary/secondary/ghost/danger | default/hover/focus/disabled |
| `Icon` | SVG inline, aria-hidden | 16/20/24 |
| `Chart` | bar/line ringkas (SVG) | trend, distribusi |

---

## 6. State: Kosong / Loading / Error / Validasi

- **Kosong (empty):** ikon + judul + 1 kalimat konteks + CTA tunggal. Contoh Input: "Belum ada data untuk wilayah ini. Mulai isi form atau import CSV."
- **Loading:** skeleton untuk tabel/KPI (bukan spinner penuh) agar layout stabil; > 2s tampilkan progress pipeline.
- **Error:** banner merah + pesan manusiawi + aksi `Coba lagi`. Jangan tampilkan stack trace. Bedakan error jaringan vs error validasi.
- **Validasi form:** error inline di bawah field + ringkasan error di atas form saat submit; field `aria-invalid=true` + `aria-describedby` ke pesan error. Pesan format: "Apa yang salah + cara perbaiki" (mis. "Frekuensi harus angka 1–7.").
- **State khusus DSS:** Rekomendasi tanpa rule aktif → tampilkan "Tidak ada rule yang cocok; jalankan ulang diagnosis atau tambah rule di Admin" (bukan kosong generik).

---

## 7. Aksesibilitas (WCAG 2.1 AA)

1. **Kontras** semua pasangan teks/bg ≥ 4.5:1 (dilihat di §4.1); teks besar ≥ 3:1.
2. **Fokus terlihat:** `outline: 3px solid var(--color-primary); outline-offset:2px` di semua kontrol; urutan DOM = urutan visual.
3. **Keyboard:** seluruh alur (termasuk Diagnosis stepper & modal) dapat dioperasikan tanpa mouse; `Esc` tutup modal; `Tab` focus-trap dalam modal.
4. **Semantik:** `<nav> <main> <table>` + `<caption>`/`scope`; heading hierarkis (h1 per layar); tombol `<button>`, link `<a>`.
5. **Ikon:** SVG `aria-hidden="true"` + label teks; bila ikon-saja, beri `aria-label`.
6. **Status bukan hanya warna:** badge pakai teks + ikon (mis. "● VALIDATED"), error pakai ikon ⚠ + teks.
7. **Form:** setiap input punya `<label>` terkait; hint & error via `aria-describedby`; `required` + `aria-required`.
8. **Chart:** sediakan tabel data alternatif / `aria-label` ringkasan angka.
9. **Motion:** `prefers-reduced-motion` matikan animasi.
10. **Target & teks:** min 44px, ukuran teks dapat di-zoom 200% tanpa rusak layout.
11. **RBAC:** elemen tersembunyi sesuai peran, bukan hanya disabled visual, agar tidak membingungkan pembaca layar.

---

## 8. Diagram Mermaid

### 8.1 Peta Navigasi Antar Layar (flowchart)
```mermaid
flowchart TD
  L[Login] --> D[Dashboard]
  D --> IN[Input Data]
  IN --> VAL{Validasi?}
  VAL -- draft --> IN
  VAL -- tervalidasi --> DG[Diagnosis]
  DG --> DE[Decision Engine / Rekomendasi]
  DE --> DR{Pimpinan}
  DR -- setujui --> ACT[Aksi / Ekspor]
  DR -- revisi --> DG
  DR -- tolak --> IN
  ACT --> ML[Monitoring & Learning Loop]
  ML --> KB[(Knowledge Base)]
  KB --> DE
  D --> RP[Laporan]
  D --> AD[Admin: Master, User, Rules, Audit]
  AD --> DE
```

### 8.2 Alur Interaksi Rumit — Rekomendasi (sequence)
```mermaid
sequenceDiagram
  participant A as Analis
  participant UI as Web UI
  participant E as Decision Engine
  participant P as Pimpinan
  participant DB as Audit/KB
  A->>UI: Isi Diagnosis (4 komponen)
  UI->>E: Kirim profil keputusan
  E->>E: Evaluasi Decision Rules (IF-THEN)
  E-->>UI: Rekomendasi + trace rule aktif
  UI->>P: Tampilkan Rekomendasi + dasar aturan
  alt Setuju
    P->>UI: Setujui
    UI->>DB: Catat + buka task monitoring
  else Revisi
    P->>UI: Minta revisi
    UI->>A: Kembalikan ke Diagnosis
  else Tolak
    P->>UI: Tolak + alasan
    UI->>DB: Catat penolakan
  end
  Note over DB,E: Learning loop: outcome -> Knowledge Base -> bobot rule
```

---

## 9. Matriks Akses (RBAC)

| Modul | Admin | Petugas Input | Analis/Validator | Pimpinan |
|---|---|---|---|---|
| Dashboard | ✓ | ringkas | ✓ | ✓ |
| Input Data | ✓ | kelola | lihat | lihat |
| Validasi | ✓ | — | ✓ | — |
| Diagnosis | ✓ | — | ✓ | lihat |
| Rekomendasi | lihat | — | lihat | setujui |
| Monitoring | ✓ | — | ✓ | lihat |
| Laporan | ✓ | — | ✓ | ✓ |
| Admin | ✓ | — | — | — |

---

## 10. Checklist Serah Terima ke Developer
- [ ] Terapkan token §4 sebagai CSS variables; jangan hardcode hex.
- [ ] Badge status wajib teks + ikon (bukan warna saja).
- [ ] Decision Engine wajib tampilkan **rule aktif (IF–THEN)** + tombol "kenapa rule ini".
- [ ] Filter global wilayah/periode/komoditas konsisten & tersimpan di URL.
- [ ] Semua layar kerja punya empty/loading/error/validasi state.
- [ ] Learning Loop (pre/post-test → KB) jangan di-scope-out; itu pembeda produk.
- [ ] Audit log mencatat aksi penting (validasi, setujui, ubah rule).
- [ ] Uji keyboard + kontras + screen reader (axe/Lighthouse ≥ AA).