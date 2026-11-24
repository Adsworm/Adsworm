#!/usr/bin/env bash
# One-time setup for scripts/voice.py: a Python environment with the free voice (Kokoro, Apache-2.0) and the
# speech recogniser that times the words, plus the two Kokoro model files (about 350 MB).
#   bash scripts/setup_voice.sh
set -euo pipefail
VENV="${VOICE_VENV:-$HOME/.venvs/voice}"
MODELS="${KOKORO_HOME:-$HOME/models/kokoro}"
python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --disable-pip-version-check kokoro-onnx soundfile faster-whisper scipy numpy
mkdir -p "$MODELS"
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$MODELS/$f" ] || curl -fsSL --retry 3 -o "$MODELS/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done
"$VENV/bin/python" -c "import kokoro_onnx, faster_whisper, soundfile, scipy; print('voice environment ready:', '$VENV')"
