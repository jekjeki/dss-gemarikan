@echo off
setlocal
cd /d "%~dp0"
title DSS GEMARIKAN

echo ============================================
echo  DSS GEMARIKAN - persiapan DB + jalankan server
echo ============================================
echo.
echo [1/2] Menyiapkan database SQLite (otomatis, tanpa install DB server)...
.venv\Scripts\python.exe -m app.seed
if errorlevel 1 (
    echo.
    echo GAGAL menyiapkan database. Kirim isi jendela ini ke tim dev.
    pause
    exit /b 1
)

echo.
echo [2/2] Menjalankan server di http://127.0.0.1:8000 ...
echo      Login default: admin / admin123
echo      Tekan Ctrl+C untuk berhenti.
echo.
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

echo.
echo Server berhenti.
pause