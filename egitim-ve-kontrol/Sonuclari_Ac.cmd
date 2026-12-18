@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "ctl=KUBFD\2026-12-19_v20_Calisma_Arsivi\2026-12-19_v20_Calisma_Arsivi_Kontrol.py"
if not exist "%ctl%" (
 echo Kontrol kodu eksik. README.md dosyasina bakin.
 exit /b 1
)
set "py=python"
if exist ".venv\Scripts\python.exe" set "py=%CD%\.venv\Scripts\python.exe"
if not exist "Bilimsel_Revizyon\Final_20261116\semaglutide_FAERS_cleaned.csv" (
 echo Ozel veri ve deney dosyalari gerekli. README.md dosyasina bakin.
 if /i not "%~1"=="test" pause
 exit /b 1
)
echo Sonuclar kontrol ediliyor. Yeniden egitim yapilmayacak.
"%py%" -u "%ctl%"
if errorlevel 1 (
 echo Kontrol basarisiz. Kurulum icin README.md dosyasina bakin.
 if /i not "%~1"=="test" pause
 exit /b 1
)
echo KONTROL TAMAMLANDI
if /i not "%~1"=="test" pause
exit /b 0
