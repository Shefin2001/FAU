#!/usr/bin/env bash
# Runs oil_plots.py with the Python environment made by install.sh.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ ! -x "$HERE/.venv/bin/python" ]; then echo "Run install.sh first."; exit 1; fi
exec "$HERE/.venv/bin/python" "$HERE/oil_plots.py" "$@"
