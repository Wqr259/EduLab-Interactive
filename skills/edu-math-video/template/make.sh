#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
"${PY:-python3}" build_audio.py
node render.mjs motion
node render.mjs stills auto
if [ "${1:-}" = video ]; then node render.mjs video "${2:-6}"; fi
