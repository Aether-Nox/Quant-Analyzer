#!/bin/bash
# the-bridge/setup_ubuntu.sh

set -e # Exit immediately if a command exits with a non-zero status

echo "[+] Initializing Institutional Environment Provisioning..."

# 1. Update and install core build tools and ZeroMQ C-libraries
sudo apt-get update -y
sudo apt-get install -y build-essential pkg-config libzmq3-dev curl git wget software-properties-common

# 2. Install Docker & Docker Compose (if not present)
if ! command -v docker &> /dev/null; then
    echo "[+] Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
fi

# 3. Install the Rust Toolchain (Nightly for advanced SIMD/AVX optimizations)
if ! command -v cargo &> /dev/null; then
    echo "[+] Installing Rust compiler..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source $HOME/.cargo/env
    rustup default nightly
fi

# 4. Install Node.js 20.x (For Next.js App Router)
if ! command -v node &> /dev/null; then
    echo "[+] Installing Node.js..."
    curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
    sudo apt-get install -y nodejs
fi

# 5. Set up IPC socket permissions
echo "[+] Configuring ZeroMQ IPC Volume Permissions..."
mkdir -p ./volumes/zmq_sockets
chmod 777 ./volumes/zmq_sockets # Allows Docker containers to write to the shared socket

echo "[SUCCESS] Ubuntu Environment Ready. Please restart your terminal for Docker/Rust groups to take effect."