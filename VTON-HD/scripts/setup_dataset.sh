#!/usr/bin/env bash
# Usage: bash scripts/setup_dataset.sh [--force]
set -euo pipefail
PY=python
# call downloader (passes through args like --force)
"$PY" scripts/kaggle_download_vitonhd.py "$@"
