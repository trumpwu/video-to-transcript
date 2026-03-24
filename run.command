#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$PROJECT_DIR/.venv"

echo "== Video-to-Transcript =="
echo "Project: $PROJECT_DIR"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 not found. Please install Python 3.11+ first."
  read -r -p "Press Enter to exit..."
  exit 1
fi

if [ ! -d "$VENV_DIR" ]; then
  echo "[INFO] Creating virtual environment..."
  python3 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"
python -m pip install --upgrade pip >/dev/null
python -m pip install -r "$PROJECT_DIR/requirements.txt"

MODEL="${MODEL:-distil-large-v3}"
LANGUAGE="${LANGUAGE:-auto}"
BEAM_SIZE="${BEAM_SIZE:-1}"

echo "[INFO] Running transcription pipeline..."
python "$PROJECT_DIR/scripts/transcribe_and_notes.py" \
  --input-dir "$PROJECT_DIR/input_videos" \
  --output-dir "$PROJECT_DIR/outputs" \
  --model "$MODEL" \
  --language "$LANGUAGE" \
  --beam-size "$BEAM_SIZE"

echo "[DONE] Outputs are in: $PROJECT_DIR/outputs"
read -r -p "Press Enter to close..."
