@echo off
setlocal
cd /d "%~dp0"
set "PY=..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=..\runtime\python.exe"
if not exist "%PY%" (
  echo Ikuti instalasi Python di README.md atau ekstrak paket lengkap Windows.
  pause
  exit /b 1
)
if not "%~1"=="" goto direct
:menu
cls
echo Robot BNU  /  04 Isyarat angka
echo.
echo [1] Simulasi webcam bebas
if exist "contoh\*.jpg" (echo [2] Contoh foto tanpa kamera) else (echo [2] Uji model tanpa kamera)
echo [3] Simulasi kamera kedua
echo [4] Sambungkan robot fisik
echo [5] Latihan webcam terpandu tanpa robot
echo [6] Keluar
choice /c 123456 /n /m "Pilih 1-6 "
if errorlevel 6 exit /b 0
if errorlevel 5 goto latihan
if errorlevel 4 goto port
if errorlevel 3 goto kedua
if errorlevel 2 goto contoh
"%PY%" -B demo.py
goto ulang
:contoh
if not exist "contoh\*.jpg" goto kosong
"%PY%" -B demo.py --contoh --simpan
goto ulang
:kosong
"%PY%" -B demo.py --cek-model
goto ulang
:latihan
"%PY%" -B demo.py --latihan
goto ulang
:kedua
"%PY%" -B demo.py --kamera 1
goto ulang
:port
"%PY%" -B pilih_port.py
:ulang
pause
goto menu
:direct
"%PY%" -B %*
exit /b %errorlevel%
