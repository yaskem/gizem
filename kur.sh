#!/usr/bin/env bash
# Kurulum: Python paketleri, Playwright, ses modeli (CC0) ve telaffuz denetçisi
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p modeller/whisper cikti
python3 -m pip install -q -r gereksinimler.txt
R=https://github.com/k2-fsa/sherpa-onnx/releases/download; T=$(mktemp -d)
ls modeller/*.onnx >/dev/null 2>&1 || { curl -fsSL $R/tts-models/vits-piper-tr_TR-fahrettin-medium.tar.bz2 | tar xj -C "$T"; cp "$T"/vits*/{*.onnx,*.json,MODEL_CARD} modeller/; }
ls modeller/whisper/*encoder* >/dev/null 2>&1 || { curl -fsSL $R/asr-models/sherpa-onnx-whisper-small.tar.bz2 | tar xj -C "$T"; cp "$T"/sherpa*/small-{encoder.int8.onnx,decoder.int8.onnx,tokens.txt} modeller/whisper/; }
rm -rf "$T"; command -v ffmpeg >/dev/null || echo "UYARI: ffmpeg kurulu değil"
node -e "require('playwright')" 2>/dev/null || [ -d "$(npm root -g)/playwright" ] || { npm i -g playwright && npx playwright install --with-deps chromium; }
echo "Hazır: python3 uret.py bolumler/dyatlov.json"
