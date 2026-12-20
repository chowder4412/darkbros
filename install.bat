@echo off
title Darkbros Installer

echo ======================================
echo     Darkbros Installer for Windows
echo ======================================

:: Check for Git
echo [~] Checking for Git...
git --version >nul 2>nul
if %errorlevel% neq 0 (
    echo [!] Git is not installed or not in PATH.
    echo [!] Please install Git from https://git-scm.com/download/win and try again.
    pause
    exit /b
)
echo [+] Git found.

:: Check for Python
echo [~] Checking for Python...
python --version >nul 2>nul
if %errorlevel% neq 0 (
    echo [!] Python is not installed or not in PATH.
    echo [!] Please install Python from https://www.python.org/downloads/ and make sure to check "Add Python to PATH".
    pause
    exit /b
)
echo [+] Python found.

:: Clone the repository
if exist "dark-bros" (
    echo [!] dark-bros directory already exists. Skipping clone.
) else (
    echo [+] Cloning dark-bros repository...
    git clone https://github.com/supabros/dark-bros.git
)

cd dark-bros

:: Install Python requirements
echo [+] Installing required python packages...
python -m pip install -r requirements.txt

echo.
echo ======================================
echo       Installation Complete!
echo ======================================
echo To run Darkbros, run this command in this terminal:
echo.
echo python Darkbros.py
echo.
echo Install the published CLI with the pipx guide below.
echo https://github.com/chowder4412/darkbros#install-the-terminal-command-from-pypi
echo.
echo Don't forget to get your API key from OpenRouter or DeepSeek!
echo ======================================
pause
