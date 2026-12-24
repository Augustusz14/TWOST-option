@echo off
cd /d "%~dp0.."
set PYTHONUTF8=1
chcp 65001 >nul
set MA=%1
if "%MA%"=="" set MA=QQQ
python -m tradingview.xuat %MA%
pause
