# DSS GEMARIKAN — Decision Support System MarCom Intervensi Ikan

Sistem pendukung keputusan untuk memilih intervensi MarCom peningkatan konsumsi
ikan sesuai pipeline: Input Data → Diagnosis (7-Tier Barrier) → Decision Engine
(rules YAML versioned) → Intervention Selection → Output 6 aspek MarCom
(Message Strategy, Channel, Activation, Partnership, Priority Level,
Monitoring & Measurement) + Learning Loop.

Stack: **FastAPI + SQLAlchemy** (SQLite default, Postgres via `DATABASE_URL`)
+ SPA vanilla JS tanpa build step.

## Menjalankan (Windows)
1. Dobel-klik `run.bat`.
   Skrip akan (a) membuat/menyiapkan database SQLite otomatis, lalu
   (b) menjalankan server di http://127.0.0.1:8000.
2. Login `admin / admin123` (akun demo lain tercantum di halaman login).

## Menjalankan (Linux/Mac)
```bash
bash run.sh
```

## Manual (bila ingin langkah terpisah)
```bat
.venv\Scripts\python.exe -m app.seed
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Catatan: pada Windows jangan memakai `--reload` bila tidak diperlukan;
`run.bat` sengaja berjalan tanpa reload agar stabil.

## FAQ Database
- **Apakah DB harus di-run / di-install terpisah?**
  Tidak. SQLite tersimpan sebagai file `gemarikan.db` dan **dibuat otomatis**
  saat server (atau `app.seed`) dijalankan. Tidak ada service yang perlu dimulai.
- **Perintah `python -m app.seed` untuk apa?**
  Opsional: memaksa persiapan skema + seed akun demo dan mencetak ringkasan
  isi DB (tabel & akun). Aman dijalankan berulang.
- **Kapan DB perlu direset?**
  Hanya bila file DB lama bentrok: rename `gemarikan.db` menjadi
  `gemarikan.db.old`, lalu jalankan ulang. File `gemarikan.db.old` yang ada
  sekarang adalah arsip DB lama — boleh diabaikan atau dihapus.

## Testing
```bat
.venv\Scripts\python.exe -m pytest
```

## Dokumentasi
- `docs/01-requirements.md` — requirements & user story (BA)
- `docs/02-design.md`, `docs/uiux-design-dss-gemarikan.md` — desain UI/UX
- `docs/03-test-report.md` — laporan QA
- API interaktif: http://127.0.0.1:8000/docs