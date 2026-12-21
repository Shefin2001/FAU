@echo off
rem Runs oil_plots.py with the Python environment made by install.bat.
if not exist "%~dp0.venv\Scripts\python.exe" (echo Run install.bat first. & exit /b 1)
"%~dp0.venv\Scripts\python.exe" "%~dp0oil_plots.py" %*
