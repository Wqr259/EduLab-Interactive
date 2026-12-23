#!/usr/bin/env bash
set -eu
cd "$1"
"${PY:-python3}" -c "import PIL"
node -e "require('playwright')"
command -v "${FFMPEG:-ffmpeg}"
echo "ALL OK"
