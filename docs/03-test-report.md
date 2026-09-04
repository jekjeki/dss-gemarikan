# Laporan QA - DSS Gemarikan (Retest Putaran 1)

## 1. Ringkasan
Pengujian ulang dilakukan terhadap klaim perbaikan developer. Berdasarkan workspace saat ini, artefak utama yang diklaim ada tidak ditemukan: `app/static/app.js`, folder `tests/`, dan `docs/04-architecture.md`. Akibatnya, UI/UX SPA tidak dapat dijalankan, testing otomatis tidak dapat diverifikasi, dan fitur Must BA tidak dapat dibuktikan memenuhi acceptance criteria.

Hasil retest: **tidak layak rilis**.

## 2. Metode dan Batasan
- Pemeriksaan struktur file workspace.
- Verifikasi klaim developer terhadap artefak yang seharusnya ada.
- Review dokumen requirements, design, dan test report sebelumnya.
- Eksekusi `pytest` tidak dapat dilakukan karena file test tidak ditemukan di workspace.
- Pengujian runtime API/UI tidak dapat dilakukan karena artefak UI dan test tidak tersedia.

## 3. Traceability terhadap Must BA dan Spesifikasi UI/UX
| Kriteria | Sumber | Status Verifikasi | Keterangan |
|---|---|---|---|
| RBAC / autentikasi | BA Must | Gagal/Tidak terbukti | `app/routers/auth.py` dan `app/security.py` ada, tetapi tidak ada test atau bukti endpoint terlindungi. |
| Input data / import | BA Must | Gagal/Tidak terbukti | Tidak ada UI `app.js`; tidak ada test import CSV. |
| Validasi data | BA Must | Gagal/Tidak terbukti | Tidak ada test validasi API/UI. |
| Dashboard KPI | BA Must | Gagal/Tidak terbukti | SPA tidak berjalan karena `app/static/app.js` hilang. |
| Laporan | BA Must | Gagal/Tidak terbukti | Tidak ada test laporan/ekspor. |
| Audit log | BA Must | Gagal/Tidak terbukti | `app/routers/system.py` ada, tetapi tidak ada test audit. |
| Decision Engine IF-THEN | UI/UX Designer | Gagal/Tidak terbukti | `app/rules/engine.py` dan YAML ada, tetapi tidak ada test dan UI tidak tersedia. |
| Learning Loop | UI/UX Designer | Gagal/Tidak terbukti | Tidak ada UI dan tidak ada test. |
| Status data / badge / state UI | UI/UX Designer | Gagal | `app.js` tidak ada. |

## 4. Test Case
| ID | Skenario | Langkah | Ekspektasi | Hasil | Severity |
|---|---|---|---|---|---|
| TC-001 | SPA JavaScript tersedia | Periksa file `app/static/app.js` | File ada dan dimuat oleh `index.html` | FAIL - file tidak ada di workspace | BLOCKER |
| TC-002 | UI wizard dapat dibuka | Buka aplikasi, login, masuk wizard | Wizard 4 langkah tampil dan berfungsi | BLOCKED - tidak dapat dijalankan karena app.js hilang | BLOCKER |
| TC-003 | Halaman hasil rekomendasi tampil | Jalankan diagnosis lalu lihat hasil | Menampilkan reasoning trace, rule aktif, confidence, rule version | BLOCKED - UI tidak ada | BLOCKER |
| TC-004 | Riwayat rekomendasi tampil | Buka halaman riwayat | Data riwayat tampil dan dapat diakses sesuai role | BLOCKED - UI tidak ada | MAJOR |
| TC-005 | Learning loop tersedia | Buka halaman learning loop | Feedback/review input dapat diproses | BLOCKED - UI dan test tidak ada | MAJOR |
| TC-006 | Test otomatis tersedia | Periksa folder `tests/` | Ada `conftest.py`, `test_engine.py`, `test_api.py` | FAIL - folder/file test tidak ditemukan | BLOCKER |
| TC-007 | pytest dapat dijalankan | Jalankan `pytest` | Semua test lulus | BLOCKED - tidak ada test | BLOCKER |
| TC-008 | Dokumen arsitektur tersedia | Periksa `docs/04-architecture.md` | File ada dan menjelaskan flow/ERD/sequence | FAIL - file tidak ditemukan | MAJOR |
| TC-009 | Endpoint wajib autentikasi | Panggil endpoint tanpa token | Ditolak dengan 401 | BLOCKED - tidak ada test runtime | MAJOR |
| TC-010 | RBAC menolak akses lintas peran | Gunakan token role rendah ke endpoint admin | Ditolak dengan 403 | BLOCKED - tidak ada test | MAJOR |
| TC-011 | Login menghasilkan token valid | Kirim kredensial valid ke endpoint auth | Token valid dikembalikan | BLOCKED - tidak ada test | MAJOR |
| TC-012 | Master data wilayah/komoditas tersedia | CRUD master data melalui API/UI | Data tersimpan dan tervalidasi | BLOCKED - tidak ada test/UI | MAJOR |
| TC-013 | Input program dapat dibuat | Kirim payload program valid | Status draft/success sesuai spec | BLOCKED - tidak ada test | MAJOR |
| TC-014 | Import CSV valid | Upload CSV format benar | Baris valid diproses, invalid ditolak | BLOCKED - tidak ada test | MAJOR |
| TC-015 | Import CSV invalid | Upload CSV rusak/kolom salah | API menolak dengan pesan jelas | BLOCKED - tidak ada test | MAJOR |
| TC-016 | Workflow status tervalidasi | Ubah status draft -> submitted -> validated/rejected -> published | Transisi ilegal ditolak | BLOCKED - tidak ada test | MAJOR |
| TC-017 | Dashboard KPI menampilkan data | Buka dashboard setelah login | KPI terisi sesuai data user/role | BLOCKED - UI tidak ada | MAJOR |
| TC-018 | Laporan/ekspor CSV berfungsi | Generate laporan dan unduh | File laporan berisi data yang benar | BLOCKED - tidak ada test | MAJOR |
| TC-019 | Audit log mencatat aksi penting | Buat/edit/rekomendasi/publish | Log tersimpan dengan user, waktu, aksi | BLOCKED - tidak ada test | MAJOR |
| TC-020 | Decision engine mengembalikan rule version | Jalankan rekomendasi | Output punya `rule_version` | BLOCKED - tidak ada test | MAJOR |
| TC-021 | Decision engine mengembalikan reasoning trace | Jalankan rekomendasi | Output punya `reasoning_trace` | BLOCKED - tidak ada test | MAJOR |
| TC-022 | Confidence score valid | Jalankan berbagai input | Skor dalam rentang yang ditentukan | BLOCKED - tidak ada test | MAJOR |
| TC-023 | Feasibility adjustment diuji | Uji kasus feasibility | Aturan downgrade/adjustment sesuai spec | BLOCKED - tidak ada test | MAJOR |
| TC-024 | Budget downgrade diuji | Uji input melebihi budget | Output menyesuaikan budget | BLOCKED - tidak ada test | MAJOR |
| TC-025 | Validasi query limit | Kirim `limit=-1` atau `limit=1000` | API menolak dengan 422 | BLOCKED - tidak ada test | MINOR |
| TC-026 | Panjang ID rekomendasi | Buat rekomendasi lalu periksa ID | ID uuid4 hex 32 karakter | BLOCKED - tidak ada test | MINOR |
| TC-027 | Index database riwayat/stats | Periksa model/migrasi/test query | Index tersedia untuk query riwayat/stats | BLOCKED - tidak ada test | MINOR |
| TC-028 | Tidak ada endpoint publik sensitif | Audit route tanpa auth | Semua route bisnis kecuali health/login terlindungi | BLOCKED - tidak ada test | MAJOR |

## 5. Temuan
### BLOCKER
1. `app/static/app.js` tidak ditemukan di workspace. Ini membuat SPA, wizard, halaman hasil, riwayat, dashboard, laporan, dan learning loop tidak dapat dijalankan.
2. Folder `tests/` dan file test pytest tidak ditemukan. Klaim developer bahwa testing nyata telah dibuat tidak dapat diverifikasi.
3. Fitur Must BA tidak dapat dibuktikan terpenuhi: RBAC, master data, input/import, validasi, dashboard, laporan, audit log, dan learning loop tidak memiliki bukti pengujian atau UI yang dapat dijalankan.

### MAJOR
4. `docs/04-architecture.md` tidak ditemukan, padahal diklaim dibuat.
5. Autentikasi dan RBAC belum terbukti. File backend auth/security ada, tetapi tidak ada test atau bukti bahwa endpoint bisnis menolak akses tanpa token atau lintas peran.
6. Workflow draft -> submitted -> validated/rejected -> published tidak memiliki bukti test.
7. Import CSV valid dan invalid tidak memiliki bukti test.
8. Laporan/ekspor CSV tidak memiliki bukti test.
9. Audit log tidak memiliki bukti test.
10. Decision engine explainability (`reasoning_trace`, `confidence_score`, `rule_version`) tidak memiliki bukti test otomatis.
11. Learning loop tidak memiliki bukti UI maupun test.
12. Endpoint sensitif tidak dapat diaudit sebagai terlindungi karena tidak ada test kontrak API.

### MINOR
13. Validasi query `limit` belum memiliki bukti test untuk nilai negatif atau melebihi batas atas.
14. Panjang ID rekomendasi uuid4 hex 32 karakter belum memiliki bukti test.
15. Index database untuk riwayat/stats belum memiliki bukti test atau dokumentasi yang dapat diverifikasi.

## 6. Rekomendasi
1. Buat dan commit `app/static/app.js`, lalu pastikan `index.html` memuat file tersebut.
2. Buat folder `tests/` beserta `conftest.py`, `test_engine.py`, dan `test_api.py`.
3. Jalankan `pytest` dan lampirkan hasil lulus sebagai bukti release gate.
4. Buat `docs/04-architecture.md` sesuai klaim developer.
5. Tambahkan test autentikasi: 401 tanpa token, 403 untuk role tidak berhak, token valid untuk peran yang berhak.
6. Tambahkan test kontrak API untuk input program, master data, import CSV, workflow status, laporan, audit log, dan learning loop.
7. Tambahkan test edge case: limit negatif, limit terlalu besar, payload invalid, CSV invalid, transisi status ilegal, dan confidence boundary.
8. Tambahkan test ID rekomendasi dan index database.
9. Pastikan semua artefak yang diklaim benar-benar ada di workspace/branch yang sama sebelum menyerahkan ke QA.

## 7. Status Temuan Sebelumnya
| Temuan Sebelumnya | Status Retest |
|---|---|
| `app/static/app.js` hilang | Masih terbuka |
| Tidak ada autentikasi/RBAC | Masih terbuka / tidak terbukti |
| Tidak ada file pytest | Masih terbuka |
| Fitur Must BA belum ada | Masih terbuka / tidak terbukti |
| `docs/04-architecture.md` tidak ditemukan | Masih terbuka |
| Tidak ada test feasibility/budget/confidence | Masih terbuka |
| `limit` tidak divalidasi | Masih terbuka / tidak terbukti |
| ID rekomendasi hanya 12 karakter | Masih terbuka / tidak terbukti |
| Tidak ada index DB | Masih terbuka / tidak terbukti |

### ISSUES
- BLOCKER: `app/static/app.js` tidak ditemukan sehingga SPA/wizard/hasil/riwayat/dashboard tidak dapat dijalankan.
- BLOCKER: Folder `tests/` dan file pytest tidak ditemukan sehingga klaim testing developer tidak dapat diverifikasi.
- BLOCKER: Fitur Must BA (RBAC, master data, input/import, validasi, dashboard, laporan, audit log, learning loop) belum dapat dibuktikan terpenuhi.
- MAJOR: `docs/04-architecture.md` tidak ditemukan.
- MAJOR: Autentikasi dan RBAC belum memiliki bukti test; endpoint bisnis tidak terbukti terlindungi.
- MAJOR: Workflow status, import CSV, laporan, audit log, dan learning loop tidak memiliki bukti test.
- MAJOR: Decision engine explainability (`reasoning_trace`, `confidence_score`, `rule_version`) tidak memiliki bukti test otomatis.
- MINOR: Validasi query `limit` belum memiliki bukti test.
- MINOR: Panjang ID rekomendasi uuid4 hex 32 karakter belum memiliki bukti test.
- MINOR: Index database untuk riwayat/stats belum memiliki bukti test.

### VERDICT: FAIL