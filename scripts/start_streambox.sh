#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CONFIG_FILE="${PROJECT_ROOT}/config/settings.json"

if ! command -v xinit >/dev/null 2>&1; then
  echo "xinit is required but not installed." >&2
  exit 1
fi

if command -v python3.12 >/dev/null 2>&1; then
  PYTHON_BIN="$(command -v python3.12)"
else
  echo "python3.12 is required but not installed." >&2
  exit 1
fi

SESSION_CMD="unclutter -idle 0.1 -root & exec \"${PYTHON_BIN}\" \"${PROJECT_ROOT}/player/streambox.py\" --config \"${CONFIG_FILE}\""

exec xinit /usr/bin/env bash -lc "${SESSION_CMD}" -- :0 -nocursor vt1 -keeptty
