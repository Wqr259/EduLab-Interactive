#!/usr/bin/env bash
set -euo pipefail
skill=$(cd "$(dirname "$0")/.." && pwd)
dest="$1/$2"
mkdir "$dest"
cp -R "$skill/template/." "$dest/"
echo "$dest"
