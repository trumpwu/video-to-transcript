@echo off
setlocal enabledelayedexpansion

set "PROJECT_DIR=%~dp0"
set "VENV_DIR=%PROJECT_DIR%\.venv"

echo == Video-to-Transcript ==
echo Project: %PROJECT_DIR%

where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.11+ first.
    pause
    exit /b 1
  )
  set "PY_CMD=python"
) else (
  set "PY_CMD=py -3"
)

if not exist "%VENV_DIR%\Scripts\python.exe" (
  echo [INFO] Creating virtual environment...
  %PY_CMD% -m venv "%VENV_DIR%"
)

call "%VENV_DIR%\Scripts\activate.bat"
python -m pip install --upgrade pip >nul
python -m pip install -r "%PROJECT_DIR%\requirements.txt"

if "%MODEL%"=="" set "MODEL=distil-large-v3"
if "%LANGUAGE%"=="" set "LANGUAGE=auto"
if "%BEAM_SIZE%"=="" set "BEAM_SIZE=1"

echo [INFO] Running transcription pipeline...
python "%PROJECT_DIR%\scripts\transcribe_and_notes.py" ^
  --input-dir "%PROJECT_DIR%\input_videos" ^
  --output-dir "%PROJECT_DIR%\outputs" ^
  --model "%MODEL%" ^
  --language "%LANGUAGE%" ^
  --beam-size "%BEAM_SIZE%"

echo [DONE] Outputs are in: %PROJECT_DIR%\outputs
pause
