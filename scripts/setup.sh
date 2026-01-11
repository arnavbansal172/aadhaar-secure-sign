#!/bin/bash
set -e

# AadhaarSecureSign - Enterprise Setup Script
# Installs Docker, Kubectl, Node.js, and sets up the environment.

echo "🚀 Initializing AadhaarSecureSign Setup..."

# Function to check command existence
command_exists() {
  command -v "$1" >/dev/null 2>&1
}

# 1. Update System
echo "📦 Updating system packages..."
sudo apt-get update -y

# 2. Install Essentials
echo "🛠 Installing essential tools..."
sudo apt-get install -y curl wget git unzip apt-transport-https ca-certificates gnupg lsb-release

# 3. Install Docker (One-Click)
if ! command_exists docker; then
    echo "🐳 Docker not found. Installing..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    sudo usermod -aG docker $USER
    echo "✅ Docker installed. Please log out and back in for group changes to take effect."
else
    echo "✅ Docker is already installed."
fi

# 4. Install Docker Compose
if ! command_exists docker-compose; then
    echo "🐳 Installing Docker Compose..."
    sudo apt-get install -y docker-compose-plugin
else
    echo "✅ Docker Compose is already installed."
fi

# 5. Install Kubectl
if ! command_exists kubectl; then
    echo "☸️ Installing Kubectl..."
    sudo mkdir -p /etc/apt/keyrings
    curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.29/deb/Release.key | sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
    echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.29/deb/ /' | sudo tee /etc/apt/sources.list.d/kubernetes.list
    sudo apt-get update
    sudo apt-get install -y kubectl
else
    echo "✅ Kubectl is already installed."
fi

# 6. Install Node.js (via NVM)
if ! command_exists node; then
    echo "🟢 Installing Node.js..."
    curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
    export NVM_DIR="$HOME/.nvm"
    [ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
    nvm install --lts
else
    echo "✅ Node.js is already installed."
fi

echo "🎉 Setup Complete! You may need to restart your terminal."
echo "   To start the environment: docker compose up --build"
