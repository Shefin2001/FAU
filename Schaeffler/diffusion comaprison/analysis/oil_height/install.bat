@echo off
rem Installer for the oil-height plotter (Windows).
rem 1. finds a Python >= 3.9, 2. makes a private environment (.venv) next to this
rem file, 3. installs the libraries from requirements.txt into it.
rem Offline PC: put wheel files into a folder "wheels" next to this file
rem (made on a connected PC with: pip download -r requirements.txt -d wheels).
setlocal
cd /d "%~dp0"
set "PY="
for %%C in ("py -3.13" "py -3.12" "py -3.11" "py -3.10" "py -3.9" "py -3" "python" "python3") do (
  if not defined PY (
    %%~C -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>&1 && set "PY=%%~C"
  )
)
if not defined PY (
  echo ERROR: no Python 3.9 or newer found.
  echo Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
  exit /b 1
)
echo Using Python: %PY%
%PY% -c "import sys; print(sys.executable, sys.version.split()[0])"

if not exist ".venv\Scripts\python.exe" (
  echo Creating private environment .venv ...
  %PY% -m venv .venv || (echo ERROR: could not create the venv & exit /b 1)
)
set "VPY=%~dp0.venv\Scripts\python.exe"
if exist "wheels\" (
  echo Installing from the local "wheels" folder ^(offline^) ...
  "%VPY%" -m pip install --no-index --find-links wheels -r requirements.txt || exit /b 1
) else (
  "%VPY%" -m pip install --upgrade pip
  "%VPY%" -m pip install -r requirements.txt || exit /b 1
)
"%VPY%" -c "import numpy, h5py, plotly, matplotlib; print('OK  numpy', numpy.__version__, '| h5py', h5py.__version__, '| plotly', plotly.__version__, '| matplotlib', matplotlib.__version__)" || exit /b 1
echo.
echo Installed. Run for example:
echo   "%~dp0oil_plots.bat" "D:\path\to\case-1.000000.dat.h5"
echo   "%~dp0oil_plots.bat" "D:\path\to\results folder"
endlocal
