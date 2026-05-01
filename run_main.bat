@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUNBUFFERED=1
echo ============================================================
echo  Kiwoom 1-min bars fetch (10 years, 005930 Samsung Electronics)
echo  Activating kiwoom32 conda env...
echo ============================================================
call "%USERPROFILE%\miniconda3\Scripts\activate.bat" kiwoom32
if errorlevel 1 (
  echo conda activate failed
  pause
  exit /b 1
)
echo Running main_com.py ...
python -u main_com.py
echo.
echo ============================================================
echo  DONE (exit=%errorlevel%)
echo ============================================================
pause
