@echo off
REM Quick WSL Installation Script for AONP
echo ==========================================
echo AONP WSL Installation
echo ==========================================
echo.

echo [1/4] Activating venv and installing requirements...
wsl.exe bash -c "cd ~/projects/fusion && source venv_wsl/bin/activate && pip install --upgrade pip && pip install -r requirements.txt"

echo.
echo [2/4] Installing OpenMC...
wsl.exe bash -c "cd ~/projects/fusion && source venv_wsl/bin/activate && pip install openmc"

echo.
echo [3/4] Running acceptance tests...
wsl.exe bash -c "cd ~/projects/fusion && source venv_wsl/bin/activate && python test_acceptance.py"

echo.
echo [4/4] Verifying installation...
wsl.exe bash -c "cd ~/projects/fusion && source venv_wsl/bin/activate && python -c 'import openmc; print(f\"OpenMC {openmc.__version__} installed\")'"

echo.
echo ==========================================
echo Installation Complete!
echo ==========================================
echo.
echo To start the API server:
echo   wsl.exe bash -c "cd ~/projects/fusion && source venv_wsl/bin/activate && uvicorn aonp.api.main:app --reload --host 0.0.0.0"
echo.
echo Then access: http://localhost:8000/docs

