#!/bin/bash

# Darkbros Installer for Linux and Termux
# https://github.com/supabros/dark-bros

echo "======================================"
echo "    Darkbros Installer Script"
echo "======================================"

# Function to detect package manager
detect_pkg_manager() {
    if command -v apt-get &> /dev/null; then
        echo "apt"
    elif command -v pkg &> /dev/null; then
        echo "pkg"
    else
        echo "unknown"
    fi
}

PKG_MANAGER=$(detect_pkg_manager)

# Update and install dependencies
echo "[+] Updating package lists..."
if [ "$PKG_MANAGER" = "apt" ]; then
    sudo apt-get update -y
    echo "[+] Installing git, python, and pip..."
    sudo apt-get install git python3 python3-pip -y
elif [ "$PKG_MANAGER" = "pkg" ]; then
    pkg update -y
    echo "[+] Installing git and python..."
    pkg install git python -y
else
    echo "[!] Unsupported package manager. Please install git, python3, and pip manually."
    exit 1
fi

# Clone the repository
if [ -d "dark-bros" ]; then
    echo "[!] dark-bros directory already exists. Skipping clone."
else
    echo "[+] Cloning dark-bros repository..."
    git clone https://github.com/supabros/dark-bros.git
fi

cd dark-bros

# Install Python requirements
echo "[+] Installing required python packages..."
if command -v pip3 &> /dev/null; then
    pip3 install -r requirements.txt
else
    pip install -r requirements.txt
fi

echo ""
echo "======================================"
echo "      Installation Complete!"
echo "======================================"
echo "To run Darkbros:"
echo "1. cd dark-bros"
echo "2. python3 Darkbros.py"
echo ""
echo "Install the published CLI with the pipx guide below."
echo "https://github.com/chowder4412/darkbros#install-the-terminal-command-from-pypi"
echo ""
echo "Don't forget to get your API key from OpenRouter or DeepSeek!"
echo "======================================"
