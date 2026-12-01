@echo off
chcp 65001 >nul
cd /d "%~dp0"
title YouTube Uye Kullanici Adlari
color 0A
echo.
echo ==============================================
echo        YouTube Uye Listesi Guncelleniyor...
echo ==============================================
echo.
python -c "import requests" 2>nul || python -m pip install -r requirements.txt
python uye.py %*
echo.
echo ==============================================
echo Islem tamamlandi! Ekrani kapatabilirsiniz.
echo ==============================================
pause
