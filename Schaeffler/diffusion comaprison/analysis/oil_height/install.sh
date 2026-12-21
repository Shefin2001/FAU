#!/usr/bin/env bash
# Installer for the oil-height plotter (Linux / macOS / Git Bash).
# 1. finds a Python >= 3.9, 2. makes a private environment (.venv) next to this
# script, 3. installs the libraries from requirements.txt into it.
# Offline machine: put wheel files into a folder "wheels" next to this script
# (made on a connected machine with: pip download -r requirements.txt -d wheels).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3.9 python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
    PY="$(command -v "$c")"; break
  fi
done
if [ -z "$PY" ]; then
  echo "ERROR: no Python 3.9 or newer found."
  echo "  openSUSE:  sudo zypper install python311     HPC (NHR@FAU):  module load python"
  exit 1
fi
echo "Using Python: $PY ($("$PY" -c 'import sys; print(sys.version.split()[0])'))"

if [ ! -x .venv/bin/python ]; then
  echo "Creating private environment .venv ..."
  if ! "$PY" -m venv .venv; then
    echo "ERROR: could not create a venv. On Debian/Ubuntu: sudo apt install python3-venv"; exit 1
  fi
fi
VPY="$HERE/.venv/bin/python"
if [ -d wheels ]; then
  echo "Installing from the local 'wheels' folder (offline) ..."
  "$VPY" -m pip install --no-index --find-links wheels -r requirements.txt
else
  "$VPY" -m pip install --upgrade pip
  "$VPY" -m pip install -r requirements.txt
fi
"$VPY" -c "import numpy, h5py, plotly, matplotlib; print('OK  numpy', numpy.__version__, '| h5py', h5py.__version__, '| plotly', plotly.__version__, '| matplotlib', matplotlib.__version__)"
chmod +x "$HERE/oil_plots.sh" 2>/dev/null || true
echo
echo "Installed. Run for example:"
echo "  $HERE/oil_plots.sh \"/path/to/case-1.000000.dat.h5\""
echo "  $HERE/oil_plots.sh \"/path/to/results_folder\""
