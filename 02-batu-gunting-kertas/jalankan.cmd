@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=..\.venv\Scripts\python.exe"
if not exist "%PY%" (
    echo Python proyek belum siap. Ikuti panduan instalasi di README.md.
    pause
    exit /b 1
)
if not "%~1"=="" goto direct
:menu
cls
echo UAS Robotika - %CD%
echo.
echo [1] Uji model tanpa webcam
echo [2] Webcam dalam mode simulasi
echo [3] Uji contoh jika dataset lengkap tersedia
echo [4] Keluar
choice /c 1234 /n /m "Pilih 1-4 "
if errorlevel 4 exit /b 0
if errorlevel 3 goto contoh
if errorlevel 2 goto kamera
"%PY%" -B demo.py --cek-model
goto ulang
:kamera
"%PY%" -B demo.py
goto ulang
:contoh
"%PY%" -B demo.py --contoh --simpan
:ulang
pause
goto menu
:direct
"%PY%" -B %*
exit /b %errorlevel%
