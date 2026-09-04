# 01 Requirements — Decision Support System GEMARIKAN

| Field | Nilai |
|---|---|
| Proyek | Decision Support System GEMARIKAN |
| Dokumen | Requirements Terupdate |
| Versi | 1.0 |
| Status | Draft untuk review tim |
| Tanggal | 2026-08-30 |
| Pemilik | Nadia — Senior Business Analyst |
| Sumber | Task user, screenshot referensi, dokumen workspace DSS Gemarikan |

## 1. Ringkasan

Sistem GEMARIKAN adalah Decision Support System (DSS) berbasis web yang membantu pemangku kepentingan program Gemarikan dalam mengumpulkan, memvalidasi, menganalisis, memantau, dan merekomendasikan tindakan berdasarkan data konsumsi ikan, produksi/distribusi perikanan, status gizi, target program, serta aktivitas intervensi.

Sistem ini dirancang untuk mengubah data program menjadi informasi visual, indikator kinerja, peringatan dini, dan rekomendasi aksi yang dapat dipertanggungjawabkan. Output utama sistem adalah dashboard keputusan, laporan monitoring & evaluasi, serta rekomendasi kebijakan/operasional yang dapat dieksekusi oleh tim program dan pimpinan.

Catatan: beberapa istilah pada tangkapan layar diasumsikan sebagai modul DSS umum: dashboard, input data, validasi, rekomendasi, laporan, dan admin. Jika hasil OCR/visual menunjukkan istilah khusus, dokumen ini perlu diselaraskan pada iterasi berikutnya.

## 2. Tujuan Bisnis

| ID | Tujuan | Indikator Keberhasilan |
|---|---|---|
| BG-01 | Meningkatkan kualitas pengambilan keputusan program Gemarikan berbasis data | 80% keputusan pimpinan didukung dashboard/rekomendasi sistem |
| BG-02 | Mempercepat penyusunan laporan monitoring & evaluasi | Waktu penyusunan laporan turun minimal 50% |
| BG-03 | Memantau capaian target konsumsi ikan, produksi, distribusi, dan gizi secara berkala | KPI utama tersedia per wilayah, periode, dan komoditas |
| BG-04 | Menemukan gap, anomali, dan risiko lebih cepat | Alert muncul saat data tidak valid, target tidak tercapai, atau tren menurun |
| BG-05 | Meningkatkan akuntabilitas dan jejak audit | Semua perubahan data, persetujuan, dan ekspor laporan tercatat di audit log |
| BG-06 | Menyediakan rekomendasi aksi yang terstandar | Rekomendasi memiliki dasar aturan, data pendukung, dan status tindak lanjut |

## 3. Persona dan Pengguna

| Persona | Peran | Kebutuhan Utama |
|---|---|---|
| Admin Sistem | Mengelola akun, peran, menu, referensi, dan konfigurasi sistem | Kontrol akses, audit, konfigurasi master data |
| Petugas Input | Mengumpulkan data dari lapangan atau sumber eksternal | Form input, import, template, validasi cepat, status data |
| Analis Program/Dinas | Memeriksa kualitas data, menganalisis tren, menyusun rekomendasi | Drill down, filter, export, model rekomendasi, laporan |
| Pimpinan/Pengambil Kebijakan | Melihat kondisi terkini dan memutuskan prioritas intervensi | Dashboard ringkas, alert, rekomendasi, status tindak lanjut |
| Auditor/Monev | Memastikan kepatuhan, konsistensi, dan jejak audit | Audit log, riwayat perubahan, laporan periodik |
| Viewer Publik Internal | Membaca hasil agregat tanpa hak edit | Dashboard read-only, laporan, definisi indikator |

## 4. Ruang Lingkup

### 4.1 In Scope

1. Manajemen pengguna, peran, dan hak akses berbasis RBAC.
2. Master data wilayah, komoditas ikan, indikator, target, periode, program, dan satuan.
3. Input data manual untuk data program, konsumsi ikan, produksi, distribusi, harga, gizi, dan aktivitas intervensi.
4. Import data massal melalui CSV/Excel dengan template dan validasi.
5. Workflow validasi data: draft, submitted, validated, rejected, published.
6. Perhitungan KPI dan agregasi data berdasarkan wilayah, periode, komoditas, dan program.
7. Dashboard monitoring: tren, capaian target, gap, ranking wilayah, dan anomali.
8. Fitur drill down dan filter untuk analisis.
9. Rekomendasi berbasis aturan/indikator, misalnya wilayah prioritas, intervensi edukasi, distribusi, atau monitoring gizi.
10. Notifikasi/alert internal untuk data tidak valid, target belum tercapai, atau tren menurun.
11. Laporan periodik dan ekspor PDF/Excel/CSV.
12. Audit log atas perubahan data, login, persetujuan, dan ekspor.
13. Integrasi API dasar untuk sumber data eksternal atau SSO, bila tersedia.
14. Antarmuka web responsive untuk desktop dan tablet.

### 4.2 Out of Scope

1. Aplikasi mobile native Android/iOS.
2. Modul pembayaran, pengadaan, keuangan, atau kontrak.
3. IoT, sensor cold chain, atau telemetri perangkat lapangan.
4. Marketplace, e-commerce, atau transaksi publik.
5. Portal publik tanpa autentikasi pada versi awal.
6. Machine learning kompleks yang membutuhkan data latih besar; versi awal menggunakan rule-based analytics.
7. Migrasi historis penuh dari sistem lama tanpa cleansing.
8. Integrasi real-time ke seluruh instansi eksternal jika API belum tersedia.

## 5. Prioritas MoSCoW

| Prioritas | Kebutuhan |
|---|---|
| Must | Login, RBAC, master data, input manual, import CSV/Excel, validasi, dashboard KPI, laporan, audit log |
| Should | Workflow approval, drill down, rekomendasi berbasis aturan, alert, responsive UI, export PDF/Excel |
| Could | Integrasi API BPS/Kemenkes/Dinas, SSO, notifikasi email/WhatsApp, GIS sederhana |
| Won't | Mobile native, IoT, pembayaran, e-commerce, AI prediktif lanjutan, portal publik anonim |

## 6. User Story dan Acceptance Criteria

### US-01 — Login dan Kontrol Akses

**Persona:** Semua pengguna  
**Prioritas:** Must

Sebagai pengguna sistem, saya ingin login dengan peran yang tepat agar hanya dapat mengakses fungsi sesuai kewenangan.

**Acceptance Criteria**
- Given pengguna terdaftar dan akun aktif
- When pengguna login dengan email/username dan password yang valid
- Then sistem mengarahkan pengguna ke dashboard sesuai peran dan menampilkan menu yang diizinkan.

- Given pengguna memiliki peran Viewer
- When pengguna mencoba membuka form input data
- Then sistem menyembunyikan tombol input dan menolak akses dengan pesan “Anda tidak memiliki hak akses”.

- Given pengguna memasukkan kredensial salah 5 kali berturut-turut
- When sistem mendeteksi percobaan gagal
- Then sistem mengunci akun sementara dan mencatat event ke audit log.

### US-02 — Kelola Master Data

**Persona:** Admin Sistem  
**Prioritas:** Must

Sebagai Admin, saya ingin mengelola master data wilayah, komoditas, indikator, target, dan program agar data dapat dianalisis konsisten.

**Acceptance Criteria**
- Given admin memiliki hak akses master data
- When admin membuat wilayah/komoditas/indikator baru
- Then sistem menyimpan data dan menampilkannya pada daftar master data.

- Given admin mengubah nama komoditas yang sudah dipakai data historis
- When admin menyimpan perubahan
- Then sistem memvalidasi dampak perubahan dan menampilkan peringatan jika data historis perlu diselaraskan.

- Given admin menghapus master data yang masih dirujuk transaksi
- When admin mencoba menghapus
- Then sistem menolak penghapusan dan menyarankan nonaktifkan.

### US-03 — Input Data Manual

**Persona:** Petugas Input  
**Prioritas:** Must

Sebagai Petugas, saya ingin memasukkan data program secara manual agar data lapangan dapat tercatat saat tidak ada file import.

**Acceptance Criteria**
- Given petugas membuka form input data
- When petugas mengisi field wajib dan menekan Simpan
- Then sistem menyimpan data dengan status Draft.

- Given field wajib kosong atau format angka tidak valid
- When petugas menekan Simpan
- Then sistem menampilkan pesan error per field dan tidak menyimpan data.

- Given petugas menyimpan data untuk periode yang sudah dikunci
- When sistem memvalidasi periode
- Then sistem menolak input dan menampilkan pesan “Periode telah dikunci”.

### US-04 — Import Data Massal

**Persona:** Petugas Input, Analis  
**Prioritas:** Must

Sebagai Petugas, saya ingin mengunggah file CSV/Excel agar banyak data dapat diproses lebih cepat.

**Acceptance Criteria**
- Given pengguna mengunduh template import
- When pengguna mengisi template lalu mengunggah file valid
- Then sistem menampilkan pratinjau jumlah baris, error, dan warning sebelum konfirmasi.

- Given file memiliki baris dengan format salah
- When pengguna menjalankan import
- Then sistem menolak baris tidak valid, menampilkan daftar error, dan tetap mengimpor baris valid jika mode partial import dipilih.

- Given pengguna memilih mode full validation
- When ada satu baris error
- Then sistem tidak menyimpan seluruh data sampai file diperbaiki.

### US-05 — Validasi Data

**Persona:** Analis Program/Dinas  
**Prioritas:** Must

Sebagai Analis, saya ingin memvalidasi data yang dikirim petugas agar dashboard hanya menampilkan data berkualitas.

**Acceptance Criteria**
- Given analis membuka daftar data status Submitted
- When analis memilih satu data dan menekan Validasi
- Then sistem mengubah status menjadi Validated dan data masuk ke perhitungan KPI.

- Given analis menemukan data tidak sesuai
- When analis menekan Tolak dan mengisi alasan
- Then sistem mengubah status menjadi Rejected dan mengirim notifikasi ke petugas.

- Given data memiliki anomali, misalnya konsumsi ikan negatif
- When data divalidasi
- Then sistem menampilkan warning dan meminta konfirmasi atau menolak sesuai aturan validasi.

### US-06 — Workflow Approval

**Persona:** Analis, Pimpinan, Admin  
**Prioritas:** Should

Sebagai Analis, saya ingin proses persetujuan data/reporting agar hasil yang dipublikasikan sudah diotorisasi.

**Acceptance Criteria**
- Given data/reporting berada pada status Ready for Approval
- When approver menekan Approve
- Then sistem mengubah status menjadi Published dan menampilkan data pada dashboard resmi.

- Given approver menolak permintaan
- When approver mengisi alasan penolakan
- Then sistem mengembalikan ke status Rejected dan mencatat jejak penolakan.

- Given pengguna mencoba approve tanpa hak persetujuan
- When sistem memeriksa role
- Then akses ditolak dan event tercatat di audit log.

### US-07 — Dashboard KPI

**Persona:** Pimpinan, Analis, Viewer  
**Prioritas:** Must

Sebagai Pimpinan, saya ingin melihat dashboard KPI Gemarikan agar dapat memahami capaian dan masalah utama dengan cepat.

**Acceptance Criteria**
- Given pengguna memiliki hak akses dashboard
- When pengguna membuka dashboard
- Then sistem menampilkan KPI utama: target, realisasi, capaian, tren, wilayah prioritas, dan status alert.

- Given pengguna memilih periode dan wilayah
- When filter diterapkan
- Then dashboard memperbarui seluruh visual sesuai filter.

- Given data belum tersedia untuk periode tertentu
- When dashboard ditampilkan
- Then sistem menampilkan empty state informatif, bukan error kosong.

### US-08 — Drill Down dan Filter Analisis

**Persona:** Analis  
**Prioritas:** Should

Sebagai Analis, saya ingin melakukan drill down dari wilayah besar ke wilayah kecil agar dapat menemukan akar masalah.

**Acceptance Criteria**
- Given pengguna melihat agregat nasional/provinsi
- When pengguna memilih wilayah atau komoditas tertentu
- Then sistem menampilkan detail data sesuai level wilayah, periode, dan indikator terkait.

- Given pengguna menerapkan kombinasi filter wilayah, komoditas, periode, dan program
- When sistem memproses filter
- Then hasil harus konsisten dengan data yang sudah divalidasi/dipublikasikan.

### US-09 — Rekomendasi Berbasis Aturan

**Persona:** Analis, Pimpinan  
**Prioritas:** Should

Sebagai Analis, saya ingin sistem menghasilkan rekomendasi aksi berdasarkan indikator agar keputusan lebih cepat dan terukur.

**Acceptance Criteria**
- Given capaian konsumsi ikan di wilayah A di bawah target selama 3 periode berturut-turut
- When sistem menjalankan aturan rekomendasi
- Then sistem menampilkan rekomendasi “prioritaskan edukasi dan distribusi komoditas ikan” beserta dasar data.

- Given data validasi menolak lebih dari 10% dari total data wilayah B
- When sistem memproses metrik kualitas data
- Then sistem merekomendasikan pembinaan petugas input wilayah B.

- Given rekomendasi dibuat
- When pengguna membuka detail rekomendasi
- Then sistem menampilkan indikator pemicu, periode, wilayah, saran aksi, dan status tindak lanjut.

### US-10 — Alert dan Notifikasi

**Persona:** Admin, Analis, Petugas  
**Prioritas:** Should

Sebagai Admin/Analis, saya ingin menerima alert saat ada masalah data atau kinerja agar dapat segera ditindaklanjuti.

**Acceptance Criteria**
- Given data belum divalidasi melewati deadline
- When sistem menjalankan monitoring
- Then sistem membuat alert dan menampilkan badge pada menu tugas.

- Given anomali tren produksi/harga/konsumsi terdeteksi
- When threshold terlampaui
- Then sistem menampilkan alert dengan tingkat prioritas.

- Given pengguna tidak memiliki hak akses wilayah tertentu
- When alert dibuat
- Then notifikasi hanya dikirim ke pengguna dengan akses wilayah terkait.

### US-11 — Laporan dan Ekspor

**Persona:** Analis, Pimpinan, Auditor  
**Prioritas:** Must

Sebagai Analis, saya ingin menghasilkan laporan periodik agar hasil analisis dapat dibagikan ke pemangku kepentingan.

**Acceptance Criteria**
- Given pengguna memilih periode, wilayah, dan jenis laporan
- When pengguna menekan Generate
- Then sistem menampilkan pratinjau laporan.

- Given laporan telah dibuat
- When pengguna menekan Export PDF/Excel/CSV
- Then sistem menghasilkan file sesuai format dan mencatat ekspor di audit log.

- Given pengguna tanpa hak ekspor
- When mencoba mengakses tombol export
- Then tombol disembunyikan atau akses ditolak.

### US-12 — Audit Log

**Persona:** Admin, Auditor  
**Prioritas:** Must

Sebagai Auditor, saya ingin melihat jejak aktivitas penting agar perubahan data dan keputusan dapat dipertanggungjawabkan.

**Acceptance Criteria**
- Given pengguna melakukan login, create, update, delete, approve, reject, import, export, atau change role
- When aktivitas terjadi
- Then sistem menyimpan audit log berisi user, waktu, aksi, objek, nilai lama/baru bila relevan, dan status.

- Given admin membuka halaman audit log
- When admin memfilter berdasarkan user, periode, atau aksi
- Then sistem menampilkan hasil yang sesuai hak akses.

- Given audit log bersifat append-only
- When pengguna mencoba menghapus log
- Then sistem menolak dan menampilkan pesan bahwa log tidak dapat dihapus.

### US-13 — Integrasi API Sumber Data

**Persona:** Admin, Analis  
**Prioritas:** Could

Sebagai Admin, saya ingin mengintegrasikan sumber data eksternal agar data dapat diperbarui otomatis bila tersedia API resmi.

**Acceptance Criteria**
- Given endpoint API eksternal tersedia dan kredensial valid
- When job integrasi dijalankan
- Then sistem menarik data, melakukan mapping, dan menyimpan sebagai data draft/validated sesuai konfigurasi.

- Given API gagal atau timeout
- When job berjalan
- Then sistem mencatat error, menampilkan status gagal, dan tidak merusak data lama.

- Given data eksternal belum divalidasi
- When data masuk
- Then sistem menandai sumber data sebagai External/API dan menampilkan indikator kualitas.

### US-14 — Antarmuka Responsive

**Persona:** Semua pengguna  
**Prioritas:** Should

Sebagai pengguna, saya ingin sistem tetap dapat digunakan di laptop dan tablet karena kegiatan monitoring sering dilakukan di lapangan atau rapat.

**Acceptance Criteria**
- Given pengguna membuka dashboard di tablet
- When layar berputar atau ukuran viewport berubah
- Then layout tetap terbaca dan menu utama dapat diakses.

- Given pengguna mengisi form di layar kecil
- When pengguna menekan tombol submit
- Then field error tetap terlihat dan tombol tidak tertutup elemen lain.

## 7. Kebutuhan Non-Fungsional

| ID | Kategori | Kebutuhan | Acceptance |
|---|---|---|---|
| NFR-01 | Keamanan | Autentikasi dan otorisasi berbasis peran | Tidak ada akses menu/data di luar hak akses |
| NFR-02 | Keamanan | Enkripsi data sensitif saat transit dan penyimpanan | Password di-hash; koneksi HTTPS |
| NFR-03 | Auditabilitas | Semua aksi kritis tercatat | Audit log dapat difilter dan diekspor |
| NFR-04 | Performa | Dashboard utama dimuat kurang dari 3 detik untuk data normal | P95 load time < 3 detik |
| NFR-05 | Performa | Import 10.000 baris diproses tanpa timeout | Job import async dengan progress |
| NFR-06 | Ketersediaan | Sistem tersedia 99,5% pada jam kerja | Monitoring uptime dan alert |
| NFR-07 | Skalabilitas | Mendukung pertumbuhan data multi-wilayah dan multi-tahun | Arsitektur modular dan query teroptimasi |
| NFR-08 | Usability | Pengguna baru dapat menyelesaikan input data tanpa pelatihan lebih dari 30 menit | User testing menunjukkan task success rate > 85% |
| NFR-09 | Aksesibilitas | Kontras warna, label form, dan navigasi keyboard dasar | Memenuhi WCAG AA untuk fitur utama |
| NFR-10 | Kualitas data | Validasi format, rentang, duplikasi, dan konsistensi wilayah | Error/warning jelas sebelum simpan |
| NFR-11 | Pemulihan | Backup harian dan restore teruji | RPO 24 jam, RTO 4 jam |
| NFR-12 | Lokalisasi | Bahasa Indonesia sebagai default | Seluruh label, pesan, dan laporan utama berbahasa Indonesia |
| NFR-13 | Kompatibilitas | Mendukung Chrome, Edge, Firefox versi terbaru | Tidak ada error UI kritis pada browser target |
| NFR-14 | Traceability | Data dashboard dapat ditelusuri ke sumber input | Drill down menampilkan sumber, status, dan periode |

## 8. Asumsi

1. Tangkapan layar referensi merujuk pada sistem DSS dengan modul utama: dashboard, input data, validasi, rekomendasi, laporan, dan admin.
2. Program Gemarikan membutuhkan data konsumsi ikan, produksi, distribusi, harga, status gizi, target wilayah, dan aktivitas intervensi.
3. Sistem versi awal adalah web application, bukan mobile native.
4. Data eksternal dapat berasal dari file atau API; jika API belum tersedia, import manual menjadi fallback.
5. Pengguna utama adalah internal pemerintah/dinas/program, bukan masyarakat umum.
6. Rekomendasi versi awal berbasis aturan bisnis dan indikator, bukan model AI prediktif kompleks.
7. Struktur wilayah mengikuti data referensi nasional/daerah yang sudah ada; jika belum tersedia, admin membuat master data secara bertahap.
8. Dokumen UI/UX yang sudah ada akan diselaraskan setelah requirements ini disetujui.
9. Istilah “cara kerja DSS” pada dokumen workspace diasumsikan sebagai alur data -> validasi -> analisis -> rekomendasi -> monitoring.
10. Jika screenshot memuat istilah khusus yang tidak terlihat jelas, istilah tersebut akan dikonfirmasi pada sesi review BA-Designer-Developer.

## 9. Risiko

| ID | Risiko | Dampak | Mitigasi |
|---|---|---|---|
| R-01 | Kualitas data input tidak konsisten | Dashboard dan rekomendasi tidak dapat dipercaya | Validasi ketat, template import, workflow approval, audit log |
| R-02 | API eksternal belum stabil atau tidak tersedia | Data tidak otomatis masuk | Fallback CSV/Excel, status integrasi, retry job |
| R-03 | Scope melebar ke operasional/transaksi | Waktu pengembangan membengkak | Tegaskan out of scope dan MoSCoW |
| R-04 | Adopsi pengguna rendah | Sistem tidak dipakai untuk keputusan | UI sederhana, onboarding, pelatihan, dashboard actionable |
| R-05 | Definisi indikator belum baku | Interpretasi KPI berbeda antar wilayah | Master indikator, glossary, approval definisi oleh bisnis |
| R-06 | Data sensitif/gizi tersebar tanpa kontrol | Risiko privasi dan keamanan | RBAC, enkripsi, audit log, masking bila diperlukan |
| R-07 | Rekomendasi dianggap terlalu otomatis | Pimpinan ragu menggunakan hasil | Tampilkan dasar aturan, data pendukung, dan status review manusia |
| R-08 | Ketergantungan pada satu sumber data | Single point of failure | Import manual, backup, monitoring integrasi |

## 10. Diagram

### 10.1 Alur Proses Bisnis Utama

```mermaid
flowchart TD
  A[Petugas Input: Input manual / Import CSV-Excel] --> B{Validasi Format}
  B -->|Tidak Valid| C[Perbaiki Data]
  C --> A
  B -->|Valid| D[Status Submitted]
  D --> E{Validasi Substansi oleh Analis}
  E -->|Ditolak| F[Revisi oleh Petugas]
  F --> A
  E -->|Disetujui| G[Status Validated]
  G --> H{Approval Publikasi}
  H -->|Ditolak| F
  H -->|Disetujui| I[Status Published]
  I --> J[Perhitungan KPI dan Agregasi]
  J --> K[Dashboard Monitoring]
  J --> L[Rekomendasi Berbasis Aturan]
  L --> M{Pimpinan Menyetujui Aksi?}
  M -->|Ya| N[Buat Tugas Intervensi / Laporan]
  M -->|Tidak| O[Catat Alasan dan Tindak Lanjut]
  N --> P[Monitoring dan Evaluasi]
  O --> P
  P --> A
```

### 10.2 Diagram Konteks Sistem

```mermaid
flowchart LR
  Admin[Admin Sistem] --> DSS[DSS GEMARIKAN]
  Petugas[Petugas Input] --> DSS
  Analis[Analis Program / Dinas] --> DSS
  Pimpinan[Pimpinan / Pengambil Kebijakan] --> DSS
  Auditor[Auditor / Monev] --> DSS

  DSS --> SSO[SSO / Autentikasi]
  DSS --> Email[Notifikasi Email]
  DSS --> API_BPS[API BPS / Statistik]
  DSS --> API_KES[API Kemenkes / Gizi]
  DSS --> API_DINAS[API Dinas / Data Lokal]
  DSS --> GIS[Data Wilayah / GIS]
  DSS --> Backup[Backup dan Restore]
```

## 11. Catatan untuk Iterasi Berikutnya

1. Designer perlu memetakan informasi dari user story ke struktur halaman, komponen, dan state UI.
2. Developer perlu mengonfirmasi ketersediaan API eksternal, format template import, dan aturan perhitungan KPI.
3. QA perlu menyiapkan test case berdasarkan acceptance criteria, terutama validasi data, RBAC, workflow, dan audit log.
4. Jika hasil review screenshot menunjukkan istilah modul yang berbeda, dokumen ini perlu diperbarui menjadi versi 1.1 dengan traceability ke sumber visual.