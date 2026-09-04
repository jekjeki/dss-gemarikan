# Spesifikasi UI/UX DSS GEMARIKAN — Versi Requirement BA

## 1. Meta Dokumen

| Item | Keterangan |
|---|---|
| Proyek | Decision Support System GEMARIKAN |
| Tujuan dokumen | Menjadi acuan UI/UX Designer, Developer, dan QA untuk membangun tampilan DSS yang mudah dipakai orang awam |
| Sumber referensi | `docs/diagram-cara-kerja-dss-gemarikan.md`, `docs/qa-diagram-cara-kerja-dss-gemarikan.md`, `docs/uiux-design-dss-gemarikan.md`, dokumen PDF Decision Logic & Model |
| Status | Draft v1.0 untuk review designer dan user |
| Prinsip utama | Rule-based, explainable, sederhana, tidak memaksa user memahami istilah teknis |

---

## 2. Tujuan Desain UI/UX

DSS GEMARIKAN harus membantu pengguna awam, misalnya tim program daerah, komunitas, atau pelaksana kampanye, untuk:

1. Mengisi kondisi wilayah dan hambatan konsumen dengan mudah.
2. Mendapatkan rekomendasi intervensi MarCom yang jelas dan bisa langsung dipakai.
3. Memahami alasan rekomendasi tanpa perlu membaca logika teknis.
4. Menindaklanjuti hasil ke rencana implementasi, monitoring, atau bahan presentasi.

---

## 3. Persona & Kebutuhan Pengguna

### Persona utama

| Persona | Kebutuhan UI | Batasan |
|---|---|---|
| Orang awam / pelaksana program | Bahasa sederhana, panduan langkah, contoh, hasil langsung bisa dipakai | Tidak paham istilah barrier, feasibility, supply context |
| Koordinator kampanye | Bisa membandingkan beberapa rekomendasi, ekspor hasil | Butuh ringkasan cepat |
| Pemilik budget pusat/daerah | Melihat prioritas, estimasi intensitas, alasan rekomendasi | Butuh kejelasan budget dan dampak |
| Designer / Developer / QA | Struktur data dan acceptance criteria jelas | Tidak boleh membuat istilah ambigu |

### Prinsip desain untuk orang awam

- Gunakan istilah:
  - “Hambatan utama”, bukan “Priority Barrier”.
  - “Kondisi wilayah”, bukan “Supply Context”.
  - “Kemampuan pelaksanaan”, bukan “Institutional Feasibility”.
  - “Tingkat kecocokan”, bukan “Confidence Score”.
  - “Kenapa rekomendasi ini muncul?”, bukan “Reasoning Trace”.
- Satu layar fokus pada satu keputusan.
- Sediakan contoh konkret, bukan hanya label abstrak.
- Hindari tabel teknis di layar utama.
- Tampilkan hasil dalam kartu rekomendasi yang mudah dibaca.
- Sediakan tombol bantuan singkat di setiap istilah penting.

---

## 4. Scope & Prioritas MoSCoW

### Must-have

| Fitur | Alasan |
|---|---|
| Wizard input 4 langkah | Mengurangi beban kognitif pengguna awam |
| Rekomendasi intervensi dalam kartu | Output utama DSS harus langsung bisa dipakai |
| Penjelasan alasan rekomendasi | DSS harus explainable |
| Ringkasan WHO / WHY / WHERE | Menjawab pertanyaan inti pengguna |
| Validasi input sederhana | Mencegah hasil kosong atau tidak valid |
| Ekspor/ringkasan hasil | Pengguna perlu membawa hasil ke rapat atau proposal |

### Should-have

| Fitur | Alasan |
|---|---|
| Tab resep pendukung | Membantu hambatan memasak/keribetan |
| Filter wilayah / segmentasi | Berguna untuk pengguna daerah |
| Badge tingkat kecocokan | Membantu prioritas rekomendasi |
| Mode cetak / PDF | Praktis untuk presentasi |
| Simpan draft | Mengurangi risiko input hilang |

### Could-have

| Fitur | Alasan |
|---|---|
| Dashboard monitoring hasil | Berguna setelah implementasi |
| Multi-user / role | Untuk tim program |
| Editor rule admin | Untuk pembaruan knowledge base |
| Rekomendasi berbasis ML advisory | Fase 2 |

### Won’t-have MVP

| Fitur | Alasan |
|---|---|
| Chatbot generatif | Tidak sesuai arsitektur rule-based MVP |
| Model ML wajib | Data historis belum cukup |
| Rule editor kompleks | Berisiko membuat sistem tidak stabil |
| Integrasi e-commerce / marketplace | Di luar scope MVP |

---

## 5. Information Architecture

### Struktur layar utama

1. **Beranda**
   - Penjelasan singkat DSS.
   - Tombol mulai rekomendasi.
   - Contoh output.
   - Bantuan / FAQ.

2. **Input Wizard**
   - Langkah 1: Siapa yang mau dibantu.
   - Langkah 2: Apa hambatan utamanya.
   - Langkah 3: Bagaimana kondisi wilayah dan ketersediaan ikan.
   - Langkah 4: Apa tujuan dan kemampuan budget/pelaksanaan.

3. **Halaman Hasil**
   - Ringkasan WHO / WHY / WHERE.
   - Kartu rekomendasi utama.
   - Penjelasan alasan.
   - Tab pendukung: resep, channel, partner, monitoring.
   - Aksi: ekspor, simpan, mulai baru.

4. **Halaman Bantuan**
   - Panduan istilah.
   - Contoh kasus.
   - Kontak / feedback.

---

## 6. User Flow Utama

### Flow orang awam

1. User membuka beranda.
2. User klik “Mulai Rekomendasi”.
3. User mengisi wizard 4 langkah.
4. Sistem memvalidasi input wajib.
5. User klik “Lihat Rekomendasi”.
6. Sistem menampilkan hasil rekomendasi.
7. User membaca kartu rekomendasi.
8. User membuka “Kenapa rekomendasi ini muncul?” bila perlu.
9. User mengekspor atau menyimpan hasil.

### Flow error

1. User mengisi wizard.
2. User meninggalkan field wajib kosong.
3. Sistem menampilkan pesan inline yang jelas.
4. User memperbaiki input.
5. Sistem mengizinkan lanjut.

### Flow loading / hasil kosong

1. User submit.
2. Sistem memproses.
3. Jika hasil ditemukan, tampilkan rekomendasi.
4. Jika tidak ada rule yang cocok, tampilkan pesan:
   - “Belum ada rekomendasi yang cukup meyakinkan.”
   - Saran: ubah hambatan, pilih wilayah, atau hubungi admin untuk update rule.

---

## 7. Wireframe Teks per Layar

### 7.1 Beranda

Layout:

- Header: Logo GEMARIKAN, menu Bantuan, tombol Mulai.
- Hero:
  - Judul: “Dapatkan Rekomendasi Kampanye Konsumsi Ikan yang Tepat”
  - Subjudul: “Isi kondisi wilayah dan hambatan, sistem akan menyarankan aktivitas, pesan, channel, dan indikator monitoring.”
  - CTA utama: “Mulai Rekomendasi”
- Section “Cara Kerja”:
  - 4 ikon langkah: Isi kondisi → Sistem menganalisis → Rekomendasi muncul → Gunakan untuk kampanye.
- Section “Contoh Hasil”:
  - Kartu contoh: Aktivitas, Pesan, Target, Monitoring.
- Footer:
  - Bantuan, feedback, asumsi.

### 7.2 Wizard — Step 1: Siapa yang mau dibantu

Judul: “Siapa yang ingin Anda bantu?”

Subjudul: “Pilih kelompok sasaran yang ingin diubah perilakunya.”

Komponen:

- Card pilihan target group:
  - Ibu rumah tangga.
  - Keluarga muda.
  - Remaja.
  - Lansia.
  - UMKM/katering.
  - Lainnya.
- Field teks “Wilayah / lokasi program”.
- Tombol: Kembali, Lanjut.

Bantuan istilah:
- “Target group adalah kelompok yang ingin kita ajak mengubah kebiasaan.”

### 7.3 Wizard — Step 2: Apa hambatan utamanya

Judul: “Apa hambatan utama kelompok ini?”

Subjudul: “Pilih hambatan yang paling sering terjadi. Anda boleh memilih lebih dari satu, tetapi tandai yang paling utama.”

Komponen:

- List 7 hambatan dengan label awam.
- Radio untuk “Hambatan paling utama”.
- Checkbox untuk “Hambatan tambahan”.
- Tooltip / info icon per hambatan.
- Contoh:
  - “Tidak tahu manfaat ikan.”
  - “Tidak sempat masak.”
  - “Tidak suka bau/rasa ikan.”
  - “Sulit dapat ikan segar.”
  - “Tidak tahu cara mengolah.”
  - “Anak/keluarga menolak.”
  - “Ikan tidak jadi kebiasaan.”

Catatan:
- Label final 7 Tier Barrier perlu divalidasi terhadap dokumen PDF.
- Untuk UI, gunakan bahasa awam, bukan kode tier teknis.

### 7.4 Wizard — Step 3: Kondisi wilayah dan ketersediaan ikan

Judul: “Bagaimana kondisi wilayah dan ketersediaan ikan?”

Subjudul: “Sistem akan menyesuaikan rekomendasi agar tidak menyarankan aktivitas yang sulit dilakukan.”

Komponen:

- Toggle / pilihan:
  - Ikan mudah didapat.
  - Ikan musiman.
  - Ikan sulit didapat.
  - Harga ikan relatif mahal.
  - Harga ikan terjangkau.
- Pilihan channel yang tersedia:
  - Pasar tradisional.
  - Toko/ritel.
  - Online.
  - Komunitas lokal.
  - Sekolah/kampus.
  - Posyandu/kader.
- Pilihan kemampuan pelaksanaan:
  - Bisa jalan sendiri.
  - Butuh partner.
  - Butuh anggaran besar.
  - Butuh izin/institusi.

Bantuan istilah:
- “Kondisi wilayah dipakai untuk memastikan rekomendasi realistis, misalnya tidak menyarankan demo masak jika tidak ada tempat atau bahan.”

### 7.5 Wizard — Step 4: Tujuan dan kemampuan budget

Judul: “Apa tujuan kampanye dan seberapa besar kemampuan anggaran?”

Subjudul: “Pilih tujuan yang ingin dicapai dan level budget yang paling mendekati.”

Komponen:

- Pilihan tujuan:
  -awareness: “Kenalkan manfaat ikan.”
  - trial: “Ajak mencoba.”
  - repeat: “Buat rutin.”
  - habit: “Jadikan kebiasaan.”
- Pilihan budget:
  - Terbatas.
  - Menengah.
  - Lapang.
- Pilihan level program:
  - Daerah / lokal.
  - Pusat / lintas daerah.
- Catatan opsional.
- Tombol: Kembali, Lihat Rekomendasi.

Bantuan istilah:
- “Budget menentukan seberapa besar aktivitas yang bisa dijalankan, misalnya konten sederhana, demo lokal, atau kampanye besar.”

### 7.6 Halaman Hasil

Header:
- Judul: “Rekomendasi untuk wilayah / kelompok ini”
- Badge tingkat kecocokan: “Sangat sesuai”, “Cukup sesuai”, “Perlu ditinjau”.
- Aksi: Ekspor PDF, Salin Ringkasan, Mulai Baru.

Section 1 — Ringkasan WHO / WHY / WHERE

- WHO: “Sasaran: Ibu rumah tangga di Cirebon.”
- WHY: “Hambatan utama: Tidak sempat dan tidak tahu cara mengolah.”
- WHERE: “Channel: Komunitas lokal dan Instagram.”

Section 2 — Kartu Rekomendasi Utama

Setiap kartu berisi:

- Judul aktivitas.
- Pesan kunci.
- Target spesifik.
- Channel.
- Partner yang disarankan.
- Prioritas pelaksanaan.
- Indikator monitoring.
- Estimasi intensitas budget.
- Tombol “Kenapa rekomendasi ini muncul?”.
- Tombol “Salin”.
- Tombol “Tambah ke rencana”.

Section 3 — Penjelasan Alasan

Isi:

- “Rekomendasi ini muncul karena Anda memilih:”
  - Sasaran: ibu rumah tangga.
  - Hambatan utama: tidak sempat.
  - Kondisi wilayah: ikan tersedia.
  - Budget: terbatas.
- “Sistem menyarankan aktivitas yang sederhana, cepat, dan tidak butuh bahan mahal.”
- “Rule yang dipakai: R-001, R-003.”
- “Catatan: hasil bisa berubah jika hambatan atau budget diubah.”

Section 4 — Tab Pendukung

- Tab “Rencana Aktivitas”.
- Tab “Pesan & Channel”.
- Tab “Resep” (muncul bila hambatan terkait memasak/keribetan).
- Tab “Monitoring”.
- Tab “Partner”.

### 7.7 Tab Resep

Judul: “Resep Pendukung”

Subjudul: “Gunakan resep ini bila hambatan utamanya adalah ribet, tidak sempat, atau tidak bisa mengolah.”

Komponen:

- Kartu resep:
  - Nama resep.
  - Waktu masak.
  - Tingkat kesulitan.
  - Bahan utama.
  - Pesan edukasi.
  - Channel penggunaan: leaflet, IG, demo, komunitas.
- Filter:
  - Cepat.
  - Hemat.
  - Anak suka.
  - Tanpa bau.
  - Bahan lokal.

---

## 8. Struktur Data UI — BA Contract

### Input wajib

| Field UI | Field API | Tipe | Catatan |
|---|---|---|---|
| Target group | `target_group` | string/array | Wajib minimal satu |
| Hambatan utama | `priority_barrier` | string | Wajib satu |
| Hambatan tambahan | `secondary_barriers` | array | Opsional |
| Kondisi wilayah | `supply_context` | object | Wajib minimal ketersediaan ikan |
| Kemampuan pelaksanaan | `institutional_feasibility` | object | Wajib minimal satu |
| Tujuan kampanye | `campaign_objective` | string | Wajib |
| Level budget | `budget_level` | string | Wajib |
| Level program | `program_level` | string | Wajib: daerah/pusat |
| Wilayah | `region` | string | Wajib |

### Output wajib

| Field UI | Field API | Tipe | Catatan |
|---|---|---|---|
| Rekomendasi | `recommended_interventions` | array | Minimal satu bila rule cocok |
| Aktivitas | `activity` | string | Wajib |
| Pesan kunci | `message` | string | Wajib |
| Target | `target` | string | Wajib |
| Channel | `channel` | array | Wajib |
| Partner | `partner` | array | Opsional |
| Prioritas | `priority_level` | string | Wajib |
| Monitoring | `monitoring_indicator` | array | Wajib |
| Alasan | `reasoning_trace` | array | Wajib |
| Tingkat kecocokan | `confidence_score` | number | Wajib, dikonversi UI ke label |

### Konversi confidence_score untuk UI

| Skor | Label UI | Warna |
|---|---|---|
| 0.80–1.00 | Sangat sesuai | Hijau |
| 0.50–0.79 | Cukup sesuai | Kuning |
| 0.00–0.49 | Perlu ditinjau | Merah/abu |

Catatan:
- Ambang batas perlu validasi dengan rule engine.
- Jangan tampilkan angka mentah ke pengguna awam.

---

## 9. Acceptance Criteria — Given / When / Then

### US-01: Wizard 4 langkah

**User story:**
Sebagai pengguna awam, saya ingin mengisi kondisi program dalam beberapa langkah sederhana, agar saya tidak bingung dengan istilah teknis.

**Acceptance criteria:**

- Given pengguna membuka DSS,
  When pengguna klik “Mulai Rekomendasi”,
  Then sistem menampilkan wizard 4 langkah dengan progress bar.

- Given pengguna berada di wizard,
  When pengguna melihat istilah teknis,
  Then istilah tersebut diganti dengan bahasa awam atau tersedia tombol bantuan.

- Given pengguna belum mengisi field wajib,
  When pengguna klik “Lanjut”,
  Then sistem menampilkan pesan error inline dan tidak memindahkan pengguna ke langkah berikutnya.

- Given pengguna sudah mengisi semua field wajib,
  When pengguna klik “Lihat Rekomendasi”,
  Then sistem mengirim input ke decision engine dan menampilkan loading state.

### US-02: Halaman hasil

**User story:**
Sebagai pengguna awam, saya ingin melihat rekomendasi yang jelas, agar saya bisa langsung menyusun aktivitas kampanye.

**Acceptance criteria:**

- Given decision engine menghasilkan rekomendasi,
  When halaman hasil tampil,
  Then sistem menampilkan ringkasan WHO, WHY, dan WHERE.

- Given rekomendasi tersedia,
  When pengguna melihat kartu rekomendasi,
  Then kartu tersebut menampilkan aktivitas, pesan, target, channel, partner, prioritas, dan indikator monitoring.

- Given ada lebih dari satu rekomendasi,
  When halaman hasil tampil,
  Then sistem menampilkan rekomendasi secara berurutan berdasarkan prioritas.

- Given tidak ada rekomendasi yang memenuhi threshold minimum,
  When pengguna submit,
  Then sistem menampilkan pesan “Belum ada rekomendasi yang cukup meyakinkan” dan saran untuk mengubah input.

### US-03: Explainability

**User story:**
Sebagai pengguna awam, saya ingin tahu kenapa rekomendasi muncul, agar saya percaya dan bisa menjelaskan ke tim.

**Acceptance criteria:**

- Given halaman hasil tampil,
  When pengguna klik “Kenapa rekomendasi ini muncul?”,
  Then sistem menampilkan penjelasan dalam bahasa awam.

- Given penjelasan ditampilkan,
  When pengguna membaca,
  Then penjelasan menyebutkan input yang dipilih, rule yang terpicu, dan alasan rekomendasi.

- Given rule ID tersedia,
  When penjelasan tampil,
  Then rule ID boleh ditampilkan dalam bentuk kecil untuk audit, tetapi bukan sebagai informasi utama.

### US-04: Tab resep

**User story:**
Sebagai pengguna awam, saya ingin resep pendukung bila hambatan utamanya adalah keribetan memasak.

**Acceptance criteria:**

- Given pengguna memilih hambatan utama yang termasuk kelompok keribetan memasak,
  When halaman hasil tampil,
  Then sistem menampilkan tab “Resep”.

- Given pengguna tidak memilih hambatan keribetan memasak,
  When halaman hasil tampil,
  Then tab “Resep” tidak ditampilkan atau ditampilkan dalam keadaan nonaktif dengan penjelasan singkat.

- Given tab resep terbuka,
  When pengguna melihat kartu resep,
  Then kartu menampilkan waktu masak, kesulitan, bahan, dan pesan edukasi.

### US-05: Ekspor hasil

**User story:**
Sebagai koordinator program, saya ingin mengekspor hasil rekomendasi, agar bisa dipakai dalam rapat atau proposal.

**Acceptance criteria:**

- Given halaman hasil tampil,
  When pengguna klik “Ekspor PDF”,
  Then sistem menghasilkan dokumen berisi ringkasan input, rekomendasi, alasan, dan monitoring indicator.

- Given halaman hasil tampil,
  When pengguna klik “Salin Ringkasan”,
  Then sistem menyalin teks ringkas yang bisa dipakai untuk pesan atau proposal.

- Given pengguna belum menyelesaikan wizard,
  When pengguna mencoba mengekspor,
  Then sistem menolak ekspor dan menampilkan pesan agar menyelesaikan input terlebih dahulu.

### US-06: Aksesibilitas dasar

**User story:**
Sebagai pengguna awam, saya ingin tampilan mudah dibaca di laptop maupun HP.

**Acceptance criteria:**

- Given pengguna membuka wizard di HP,
  When layar tampil,
  Then komponen input tetap dapat digunakan tanpa zoom berlebihan.

- Given pengguna menggunakan keyboard,
  When navigasi wizard dilakukan,
  Then semua tombol dan field dapat dijangkau dengan keyboard.

- Given sistem menampilkan pesan error,
  When error terjadi,
  Then pesan tidak hanya mengandalkan warna, tetapi juga teks.

---

## 10. Copywriting untuk Orang Awam

### Istilah teknis → istilah UI

| Istilah teknis | Istilah UI |
|---|---|
| Target Group | Siapa yang mau dibantu |
| Priority Barrier | Hambatan utama |
| Supply Context | Kondisi wilayah dan ketersediaan ikan |
| Institutional Feasibility | Kemampuan pelaksanaan |
| Intervention Selection | Rekomendasi aktivitas |
| Message Strategy | Pesan kunci |
| Channel | Tempat menyebarkan pesan |
| Activation | Cara menjalankan aktivitas |
| Partnership | Partner yang bisa diajak kerja sama |
| Monitoring Indicator | Cara mengukur keberhasilan |
| Reasoning Trace | Kenapa rekomendasi ini muncul |
| Confidence Score | Tingkat kecocokan |
| Learning Loop | Catatan hasil untuk perbaikan |

### Contoh kalimat hasil

- “Berdasarkan kondisi yang Anda pilih, sistem menyarankan aktivitas yang sederhana dan tidak butuh bahan mahal.”
- “Rekomendasi ini cocok untuk wilayah dengan ikan tersedia dan budget terbatas.”
- “Jika hambatan utama adalah tidak sempat, gunakan resep cepat dan pesan bergizi.”
- “Pantau keberhasilan dengan menghitung berapa orang yang mencoba resep dalam 30 hari.”

---

## 11. Komponen UI Wajib

### Komponen wizard

- Progress stepper.
- Card pilihan.
- Radio button.
- Checkbox.
- Dropdown.
- Textarea opsional.
- Info tooltip.
- Inline validation.
- Tombol Lanjut / Kembali.
- Tombol Lihat Rekomendasi.

### Komponen hasil

- Summary card WHO/WHY/WHERE.
- Recommendation card.
- Confidence badge.
- Accordion “Kenapa rekomendasi ini muncul?”.
- Tab pendukung.
- Recipe card.
- Monitoring checklist.
- Export button.
- Empty state.
- Error state.

---

## 12. State & Edge Case

| Kondisi | Tampilan |
|---|---|
| Semua input valid | Hasil rekomendasi muncul |
| Field wajib kosong | Error inline di field terkait |
| Tidak ada rule cocok | Empty state dengan saran ubah input |
| Rule cocok tapi confidence rendah | Rekomendasi muncul dengan badge “Perlu ditinjau” |
| Proses engine gagal | Error state dengan tombol coba lagi |
| Input berubah setelah hasil | Tombol “Perbarui Rekomendasi” muncul |
| Budget terlalu kecil untuk aktivitas besar | Sistem memberi alternatif aktivitas sederhana |
| Supply tidak mendukung | Sistem tidak merekomendasikan aktivitas yang butuh bahan segar |

---

## 13. Asumsi

1. MVP tidak perlu login.
2. Pengguna utama adalah pelaksana program atau komunitas, bukan data scientist.
3. Rule engine menghasilkan rekomendasi berdasarkan IF-THEN, bukan ML wajib.
4. Confidence score tersedia di API, tetapi UI menampilkan label awam.
5. Tab resep adalah pendukung, bukan bagian utama rekomendasi.
6. Label 7 Tier Barrier di file ini adalah draft untuk desain; mapping final perlu validasi dokumen PDF.
7. Level budget sementara menggunakan “Terbatas / Menengah / Lapang”; nominal atau rentang operasional masih open question.

---

## 14. Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Istilah masih terlalu teknis | Orang awam bingung | Gunakan copywriting awam dan tombol bantuan |
| Label 7 Tier Barrier belum final | UI bisa perlu redesign | Tandai sebagai draft dan validasi cepat |
| Budget tidak punya definisi operasional | Rekomendasi tidak konsisten | Gunakan label sementara dan minta konfirmasi user |
| Terlalu banyak pilihan input | User lelah | Batasi field wajib, sisanya opsional |
| Reasoning trace terlalu panjang | Tidak dibaca | Tampilkan ringkas, detail opsional |
| Confidence score tidak jelas | User tidak percaya | Gunakan badge dan penjelasan singkat |
| Tab resep dianggap inti | Mengacaukan hasil | Posisikan sebagai tab pendukung |

---

## 15. Open Questions untuk User

1. Apakah 7 hambatan yang ditampilkan sudah sesuai dokumen PDF?
2. Apakah target group utama MVP: ibu rumah tangga, keluarga muda, remaja, UMKM, atau lainnya?
3. Apakah budget perlu memakai nominal, persentase, atau level kualitatif?
4. Apakah pengguna boleh menyimpan draft?
5. Apakah hasil perlu diekspor ke PDF/Excel?
6. Apakah rekomendasi perlu menampilkan estimasi biaya per aktivitas?
7. Apakah ada batasan channel tertentu per wilayah?
8. Apakah tab resep perlu konten asli dari GEMARIKAN atau placeholder dulu?

---

## 16. Handoff ke Designer

Raka dapat menggunakan dokumen ini sebagai acuan wireframe final.

Fokus desain:
- Buat wizard 4 langkah yang ramah orang awam.
- Gunakan card dan ikon, bukan tabel teknis.
- Tampilkan rekomendasi dalam kartu yang mudah dibaca.
- Buat tombol “Kenapa rekomendasi ini muncul?” sebagai elemen kepercayaan.
- Pisahkan tab resep sebagai pendukung.
- Gunakan bahasa UI yang sederhana dan konsisten.

Yang perlu divalidasi ke user:
- Label final 7 hambatan.
- Level budget.
- Persona target utama.
- Apakah ada kebutuhan login atau simpan draft.

---

## 17. Handoff ke Developer

Bagas dapat memetakan field UI ke API contract:

- Input wizard → payload `POST /api/v1/recommendation`.
- Output kartu rekomendasi → `recommended_interventions`.
- Penjelasan alasan → `reasoning_trace`.
- Badge kecocokan → `confidence_score` yang dikonversi ke label UI.
- Tab resep → filter berdasarkan kelompok barrier memasak/keribetan.

Developer tidak perlu menampilkan istilah teknis ke pengguna awam.

---

## 18. Handoff ke QA

Sinta dapat membuat test case dari acceptance criteria:

- Wizard validasi wajib.
- Navigasi 4 langkah.
- Error state.
- Hasil kosong.
- Confidence label.
- Reasoning trace.
- Tab resep muncul sesuai barrier.
- Ekspor hasil.
- Responsif mobile.
- Aksesibilitas dasar.

Prioritas QA:
1. Flow happy path.
2. Validasi input.
3. Explainability.
4. Edge case tidak ada rule cocok.
5. Responsif dan copywriting.