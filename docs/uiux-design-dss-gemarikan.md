# UI/UX Design — DSS GEMARIKAN
**Versi:** 2.0 (terkonsolidasi)
**Penulis:** Raka (Senior Product Designer)
**Status:** Siap di-review QA & di-implement dev
**Catatan konsolidasi:** Dokumen ini menggabungkan `uiux-design-dss-gemarikan.md` (v1) + `uiux-supply-context-dss-gemarikan.md` menjadi satu sumber kebenaran UI/UX. File supply-context lama kini berupa redirect. Tidak ada perubahan prinsip desain; Langkah 3 yang sebelumnya terpisah kini menjadi bagian utuh.

---

## 1. Ringkasan & Prinsip Desain

DSS GEMARIKAN dipakai oleh **orang awam**: perencana kampanye, tim dinas, penyuluh. Mereka bukan analis data. Maka UI dirancang sebagai **pemandu keputusan**, bukan dashboard.

**Prinsip:**
1. **Bahasa sehari-hari, bukan jargon.** "7-Tier Barrier" → "Hambatan utama warga". "Supply Context" → "Kondisi ikan di wilayah".
2. **Satu keputusan per layar.** Wizard 4 langkah mengikuti 4 komponen keputusan (slide 2).
3. **Explainability by design.** Setiap rekomendasi bisa dibuka alasannya (selaras `reasoning_trace` + `confidence_score`).
4. **Aman untuk yang ragu.** Semua input bisa di-ubah, tidak ada "submit permanen" sebelum halaman hasil.
5. **Ramah aksesibilitas** — WCAG 2.1 AA (kontras, target sentuh, navigasi keyboard, label form).

---

## 2. Persona & Kebutuhan

| Persona | Kebutuhan utama | Frustrasi yang dihindari |
|---|---|---|
| Perencana kampanye dinas | Rekomendasi konkret + alasan yang bisa dipertanggungjawabkan ke atasan | Output "hitam", tidak tahu kenapa |
| Penyuluh lapangan | Alur cepat, bahasa lokal, bisa dipakai di HP | Wizard panjang, istilah teknis |
| Manajer program | Prioritas & indikator ukur jelas | Rekomendasi tanpa cara evaluasi |

---

## 3. Information Architecture (IA)

```
DSS GEMARIKAN
├── Beranda / Dashboard
│   ├── [Mulai Rekomendasi Baru]  → Wizard
│   ├── Rekomendasi tersimpan (riwayat)
│   └── Bantuan / Tentang metode
├── Wizard Rekomendasi (4 langkah + Review)
│   ├── 1. Siapa sasarannya?        (Target Group)
│   ├── 2. Apa hambatannya?         (Priority Barrier — 7 Tier)
│   ├── 3. Bagaimana kondisi ikan?  (Supply Context)   ← LENGKAP di §5.3
│   ├── 4. Seberapa siap & berapa anggaran? (Institutional Feasibility + Budget)
│   └── Review & Hitung Rekomendasi
├── Halaman Hasil (Rekomendasi)
│   ├── Ringkasan APA–SIAPA–KENAPA–DI MANA–BAGAIMANA UKUR
│   ├── Kartu intervensi (Message/Channel/Activation/Partnership/Priority/Monitoring)
│   ├── "Kenapa rekomendasi ini muncul?" (reasoning trace)
│   └── Tab Resep (muncul bila barrier = Ability to Prepare & Cook)
└── Ekspor / Cetak
```

---

## 4. User Flow

```
Beranda
  └─[Mulai]→ Step1 Target ──→ Step2 Barrier ──→ Step3 Supply ──→ Step4 Feasibility/Budget
                (back)          (back)            (back)            (back)
                                                                  └─[Review]→ Hitung
                                                                                │
                                                                  engine: IF-THEN + reasoning_trace
                                                                                ▼
                                                                          Halaman Hasil
                                                                          ├─ buka "Kenapa?"
                                                                          ├─ buka Tab Resep (kondisional)
                                                                          ├─ ubah input → kembali ke wizard (pertahankan jawaban)
                                                                          └─ Ekspor / Simpan
```

Aturan alur:
- Progress bar 4 titik selalu terlihat; langkah aktif diberi penanda.
- Tombol "Lanjut" nonaktif sampai ada pilihan valid (dengan pesan helper, bukan diam-diam).
- "Kembali" tidak menghapus input yang sudah diisi.

---

## 5. Wireframe per Layar

### 5.1 Beranda
```
┌───────────────────────────────────────────────┐
│  GEMARIKAN · DSS Rekomendasi MarCom            │
├───────────────────────────────────────────────┤
│  Halo, mari pilih intervensi yang tepat.       │
│                                                │
│   ┌──────────────────────────────────────┐    │
│   │  ▶ Mulai Rekomendasi Baru             │    │
│   └──────────────────────────────────────┘    │
│                                                │
│  Rekomendasi terakhir                          │
│   • Cirebon · Ibu muda · Harga → [lihat]       │
│   • Yogyakarta · Keluarga · Keribetan → [lihat]│
│                                                │
│  [?] Tentang metode ini                        │
└───────────────────────────────────────────────┘
```

### 5.2 Step 1 — Target Group
```
Langkah 1 dari 4  ▓░░░  Siapa sasarannya?
┌───────────────────────────────────────────────┐
│ Pilih kelompok yang ingin kita ubah           │
│ kebiasaannya makan ikan.                       │
│                                                │
│  ( ) Pekerja muda kota      ( ) Keluarga muda │
│  ( ) Ibu hamil              ( ) Lansia         │
│  ( ) Warga pesisir          ( ) Lainnya…       │
│                                                │
│  [ ← Kembali ]                    [ Lanjut → ] │
└───────────────────────────────────────────────┘
```
Microcopy helper: "Kalau belum yakin, pilih yang paling dekat dengan programmu — bisa diubah nanti."

### 5.3 Step 3 — Supply Context  *(bagian yang dikonsolidasi)*

**Tujuan:** mengumpulkan 4 dimensi pasokan dengan bahasa awam, lalu memetakannya ke 3 kategori engine (`STRONG / MODERATE / WEAK`) sesuai slide 2.

**4 pertanyaan awam → dimensi teknis:**

| # | Pertanyaan UI | Dimensi | Opsi → nilai |
|---|---|---|---|
| 3a | "Ikan segar mudah ditemukan sepanjang tahun?" | Ketersediaan | Ya selalu=+1 · Musiman=0 · Jarang=-1 |
| 3b | "Bagaimana warga menjangkau tempat beli ikan?" | Akses | Dekat&mudah=+1 · Perlu perjalanan=0 · Terbatas=-1 |
| 3c | "Pilihan jenis ikan yang dijual?" | Keragaman | Beragam=+1 · Terbatas=0 · Sangat sedikit=-1 |
| 3d | "Harga ikan dibanding daya beli warga?" | Harga | Terjangkau=+1 · Sedang=0 · Mahal=-1 |

**Aturan pemetaan (deterministik, untuk QA):**
```
score = sum(3a..3d)  // rentang -4 .. +4
STRONG   (Mendukung)        : score >= +2  DAN tidak ada dimensi = -1
MODERATE (Cukup Mendukung)  : score -1 .. +1, ATAU score>=2 tapi ada satu -1
WEAK     (Tidak Mendukung)  : score <= -2  ATAU  harga=-1 DAN ketersediaan=-1
```
> Override terakhir meniru logika Rule 3 (slide 3): bila ikan **tidak terjangkau** *dan* **jarang**, intervensi harus "supply/access first" → supply wajib WEAK.

**Wireframe:**
```
Langkah 3 dari 4  ▓▓░  Bagaimana kondisi ikan di wilayah ini?
┌───────────────────────────────────────────────┐
│ 4a. Ikan segar mudah ditemukan sepanjang tahun?│
│   ( ) Ya, selalu ada                          │
│   ( ) Hanya musim tertentu                    │
│   ( ) Jarang / sering kosong                  │
│                                                │
│ 4b. Warga menjangkau tempat beli ikan?         │
│   ( ) Dekat & mudah            ( ) Perlu jauh  │
│   ( ) Sangat terbatas                          │
│                                                │
│ 4c. Pilihan jenis ikan?                        │
│   ( ) Beragam   ( ) Terbatas   ( ) Sedikit     │
│                                                │
│ 4d. Harga vs daya beli warga?                  │
│   ( ) Terjangkau ( ) Sedang ( ) Mahal          │
│                                                │
│  ℹ️ Kami akan merangkumnya jadi: Mendukung /   │
│     Cukup / Terbatas.                          │
│  [ ← Kembali ]                    [ Lanjut → ] │
└───────────────────────────────────────────────┘
```

**Microcopy:**
- Judul: "Bagaimana kondisi ikan di wilayah ini?"
- Helper: "Jawab sesuai kenyataan di lapangan, bukan harapan. Ini menentukan apakah promosi saja cukup, atau perlu memperbaiki pasokan dulu."
- Tooltip jargon "Supply Context": "Kondisi ketersediaan, akses, keragaman, dan harga ikan — faktor yang membuat warga bisa (atau tidak) makan ikan."
- Empty-state (belum pilih): "Pilih salah satu di setiap pertanyaan untuk lanjut."
- Hasil ringkas (setelah terisi): "Rangkuman wilayah ini: **Cukup Mendukung** — ikan ada, tapi harga agak tinggi."

**State & edge case:**
- Belum lengkap → "Lanjut" nonaktif + helper merah lembut (bukan merah error keras).
- Kontradiksi (mis. "selalu ada" + "sangat terbatas") → tampilkan konfirmasi inline: "Terdengar bertentangan — mau periksa lagi?" (tetap bisa lanjut).
- Offline / HP kecil → opsi jadi kartu bertumpuk, target sentuh min 44px.

**Aksesibilitas Langkah 3:**
- Tiap pertanyaan = `fieldset` + `legend` (dibaca screen reader sebagai grup).
- Radio punya label teks penuh, bukan hanya ikon.
- Rangkuman kategori memakai ikon + teks + warna (tidak andalkan warna saja).

### 5.4 Step 2 & Step 4 (ringkas, tidak berubah)
- **Step 2 (Barrier):** 7 kartu hambatan, pilih **dominan** (radio) + opsional "hambatan kedua". Label awam per tier (mis. Tier 4 → "Merepotkan menyiapkan/memasak").
- **Step 4 (Feasibility + Budget):** dua pertanyaan — "Seberapa siap lembaga menjalankan?" (High/Medium/Low) + "Rentang anggaran?" (Terbatas/Sedang/Lapang). Budget = refinement prioritas, bukan filter keras (sesuai catatan BA).

### 5.5 Halaman Hasil
```
┌───────────────────────────────────────────────┐
│ Rekomendasi untuk: Keluarga muda · Yogyakarta  │
│ Keyakinan sistem: ████████░░ 82%  [?]          │
│                                                │
│ APA        Demo masak cepat + resep simpel     │
│ SIAPA      Ibu muda, anak balita               │
│ KENAPA     Hambatan utama: keribetan memasak   │
│ DI MANA    Komunitas arisan + Instagram        │
│ UKUR       % ibu mencoba resep dalam 30 hari   │
│                                                │
│  [ Kenapa rekomendasi ini muncul? ▾ ]          │
│  [ 🍳 Resep pendukung ]                        │
│  [ Ekspor PDF ]  [ Ubah jawaban ]  [ Simpan ]  │
└───────────────────────────────────────────────┘
```
Blok "Kenapa?" membuka `reasoning_trace` dalam bahasa manusia:
> "Aturan #2 terpicu: sasaran = keluarga muda, hambatan = pengetahuan/gizi, pasokan cukup, lembaga siap → kami sarankan pendekatan edukasi. Pasokan wilayahmu **Cukup Mendukung**, jadi promosi bisa langsung jalan tanpa perbaikan rantai pasok dulu."

---

## 6. Design System

### 6.1 Warna (token; sumber detail di `design/tokens/dss-gemarikan.tokens.json`)
| Token | Nilai | Pakai |
|---|---|---|
| `color.primary` | #0B5FA5 | aksi utama, header |
| `color.primary-contrast` | #FFFFFF | teks di primary |
| `color.accent` | #1F9D6B | sukses, "Mendukung" |
| `color.warn` | #C77700 | "Cukup Mendukung" |
| `color.danger` | #B3261E | "Terbatas", error |
| `color.surface` | #FFFFFF | latar kartu |
| `color.bg` | #F2F6FA | latar halaman |
| `color.text` | #1A2733 | teks utama (kontras AA) |
| `color.muted` | #5A6B7B | teks bantu |

Rambu supply: Mendukung=accent, Cukup=warn, Terbatas=danger — **selalu** ditemani ikon & teks.

### 6.2 Tipografi
- Display (judul wizard): 28/36 semibold
- H2 (kartu): 20/28 semibold
- Body: 16/24 regular (min 16px untuk awam)
- Helper/label kecil: 14/20, warna `muted` (tetap kontras AA)

### 6.3 Spacing & Radius
- Skala 4px: 4/8/12/16/24/32/48
- Kartu radius 12, tombol radius 8, padding kartu 24
- Target sentuh min 44×44

### 6.4 Komponen
- **OptionCard** (radio besar): border 2px, state selected = border primary + checkmark + bg tint.
- **ProgressBar** 4 langkah: label teks "Langkah X dari 4".
- **TracePanel**: accordion, isi daftar aturan terpicu + skor.
- **ConfidenceMeter**: bar + persen + tooltip (jangan bikin angka terasa "benar mutlak").
- **TooltipJargon**: ikon (i) / teks bergaris putus, terbuka via hover **dan** fokus keyboard.

---

## 7. Microcopy — Prinsip
- Aktif, singkat, tanpa jargon; angka & waktu konkret ("30 hari").
- Jangan menyalahkan pengguna; gunakan "bisa diubah nanti".
- Jargon teknis selalu punya padanan awam di label; istilah asli hanya di tooltip.

---

## 8. Aksesibilitas (WCAG 2.1 AA) — Checklist
- [x] Kontras teks ≥ 4.5:1, elemen UI ≥ 3:1.
- [x] Semua fungsi via keyboard; urutan fokus logis wizard.
- [x] Radio/fieldset berlabel; error diumumkan via `aria-live`.
- [x] Tidak andalkan warna saja (ikon+teks pada supply & confidence).
- [x] Teks bisa di-zoom 200% tanpa layout rusak.
- [x] `prefers-reduced-motion` untuk animasi transisi langkah.

---

## 9. Pemetaan ke API Contract (untuk dev/QA)
| Elemen UI | Field request | Catatan |
|---|---|---|
| Step1 | `target_group` | enum sesuai knowledge base |
| Step2 | `priority_barrier` | 1..7, + opsional `secondary_barrier` |
| Step3 | `supply_context` | UI kirim 4 dimensi mentah **dan/atau** kategori; engine sahkan kategori |
| Step4 | `institutional_feasibility`, `budget_band` | |
| Hasil | `recommendation`, `reasoning_trace[]`, `confidence_score` | |

> **Enum supply (kunci konsolidasi):** `STRONG | MODERATE | WEAK`. Pastikan identik dengan YAML rule engine.

---

## 10. Open Questions UI
1. Label final 7 tier barrier (BA/user) — saat ini pakai terjemahan sementara.
2. Apakah budget perlu slider atau cukup 3 band? (sementara: 3 band).
3. Sumber konten Tab Resep (statis vs API).