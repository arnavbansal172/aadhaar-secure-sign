# Installation Guide - AadhaarSecureSign

This guide provides step-by-step instructions for setting up the AadhaarSecureSign platform on your local machine or server.

---

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Installation Methods](#installation-methods)
3. [Docker Installation (Recommended)](#docker-installation-recommended)
4. [Manual Installation](#manual-installation)
5. [Post-Installation Setup](#post-installation-setup)
6. [Verification](#verification)
7. [Updating](#updating)
8. [Uninstallation](#uninstallation)

---

## System Requirements

### Minimum Hardware
- **CPU**: 2 cores
- **RAM**: 4 GB
- **Storage**: 10 GB free space
- **Network**: Internet connection for Docker image pulls

### Recommended Hardware
- **CPU**: 4+ cores
- **RAM**: 8+ GB
- **Storage**: 20+ GB SSD
- **Network**: Stable broadband connection

### Supported Operating Systems
| OS | Version | Status |
|----|---------|--------|
| Ubuntu | 20.04+ | ✅ Fully Supported |
| Debian | 11+ | ✅ Fully Supported |
| macOS | 12+ | ✅ Fully Supported |
| Windows | 10/11 (WSL2) | ✅ Supported |
| CentOS | 8+ | ⚠️ Limited Testing |

---

## Installation Methods

### Method 1: Docker (Recommended)
Best for quick setup and production deployments.

### Method 2: Manual Installation
Best for development and customization.

---

## Docker Installation (Recommended)

### Step 1: Install Docker

**Ubuntu/Debian:**
```bash
# Update package index
sudo apt update

# Install prerequisites
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common

# Add Docker's official GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add your user to docker group (optional, avoids sudo)
sudo usermod -aG docker $USER
newgrp docker
```

**macOS:**
```bash
# Install Docker Desktop from https://docker.com/products/docker-desktop
# Or using Homebrew:
brew install --cask docker
```

**Windows:**
1. Enable WSL2: `wsl --install`
2. Download Docker Desktop from https://docker.com/products/docker-desktop
3. Enable WSL2 backend in Docker Desktop settings

### Step 2: Clone Repository

```bash
git clone https://github.com/yourusername/aadhaar-secure-sign.git
cd aadhaar-secure-sign
```

### Step 3: Run Setup Script

```bash
chmod +x setup.sh
./setup.sh
```

### Step 4: Build and Start Services

```bash
# Build all images and start containers
docker compose up -d --build

# Wait for services to initialize (2-3 minutes)
sleep 120
```

### Step 5: Verify Installation

```bash
# Check container status
docker compose ps

# Expected output:
# NAME                                     STATUS
# aadhaar-secure-sign-gateway-1            Up
# aadhaar-secure-sign-identity-service-1   Up
# aadhaar-secure-sign-org-service-1        Up
# aadhaar-secure-sign-signing-service-1    Up
# aadhaar-secure-sign-biometric-service-1  Up
# aadhaar-secure-sign-face-service-1       Up
# aadhaar-secure-sign-payment-service-1    Up
# aadhaar-secure-sign-web-portal-1         Up
# aadhaar-secure-sign-db-1                 Up
```

### Step 6: Run Health Check

```bash
./scripts/health_check.sh
```

---

## Manual Installation

### Step 1: Install Dependencies

**Ubuntu/Debian:**
```bash
# System packages
sudo apt update
sudo apt install -y build-essential libssl-dev python3.11 python3-pip nodejs npm postgresql

# Python dependencies
pip3 install fastapi uvicorn pycryptodome opencv-python-headless

# Node.js dependencies
npm install -g yarn
```

### Step 2: Clone and Setup

```bash
git clone https://github.com/yourusername/aadhaar-secure-sign.git
cd aadhaar-secure-sign
```

### Step 3: Build C Crypto Library

```bash
cd services/crypto-core
make
sudo make install
cd ../..
```

### Step 4: Setup Each Service

**Identity Service (Node.js):**
```bash
cd services/identity-service
npm install
npm run build
npm start &
cd ../..
```

**Org Service (Python):**
```bash
cd services/org-service
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 &
cd ../..
```

**Signing Service (Python):**
```bash
cd services/signing-service
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8001 &
cd ../..
```

**Biometric Service (Python):**
```bash
cd services/biometric-service
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8002 &
cd ../..
```

**Face Service (Python):**
```bash
cd services/face-service
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8003 &
cd ../..
```

**Payment Service (Python):**
```bash
cd services/payment-service
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8004 &
cd ../..
```

---

## Post-Installation Setup

### Configure Environment Variables

Create `.env` file in project root:

```env
# Database Configuration
POSTGRES_USER=admin
POSTGRES_PASSWORD=your_secure_password_here
POSTGRES_DB=aadhaar_platform
DATABASE_URL=postgresql://admin:your_secure_password_here@localhost:5432/aadhaar_platform

# Service Ports
IDENTITY_SERVICE_PORT=3001
ORG_SERVICE_PORT=8000
SIGNING_SERVICE_PORT=8001
BIOMETRIC_SERVICE_PORT=8002
FACE_SERVICE_PORT=8003
PAYMENT_SERVICE_PORT=8004

# Security
JWT_SECRET=your_jwt_secret_here
ENCRYPTION_KEY=your_32_byte_encryption_key_here

# Payment Gateway (Sandbox)
PAYMENT_MODE=SANDBOX
RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxxxx
RAZORPAY_KEY_SECRET=your_test_secret
```

### Initialize Database

```bash
# Using Docker
docker compose exec db psql -U admin -d aadhaar_platform -f /init.sql

# Manual
psql -U admin -d aadhaar_platform -f scripts/init.sql
```

### Configure TLS (Production)

For HTTPS in production, edit `docker-compose.yml`:

```yaml
gateway:
  labels:
    - "traefik.http.routers.gateway.tls=true"
    - "traefik.http.routers.gateway.tls.certresolver=letsencrypt"
```

---

## Verification

### Quick Test

```bash
# Test gateway
curl http://localhost/

# Test identity service
curl -X POST http://localhost/api/identity/verify-geo \
  -H "Content-Type: application/json" \
  -d '{"pincode": "110001", "state": "Delhi", "district": "New Delhi"}'

# Test signing service (C crypto)
curl http://localhost/api/sign/health

# Test biometric service
curl http://localhost/api/biometric/device/info

# Test payment service
curl http://localhost/api/payment/health
```

### Run Full Test Suite

```bash
python3 tests/integration_test.py
```

Expected: 16/16 tests passing

---

## Updating

### Docker Method

```bash
# Pull latest changes
git pull origin master

# Rebuild and restart
docker compose down
docker compose up -d --build
```

### Manual Method

```bash
# Pull latest changes
git pull origin master

# Rebuild C library
cd services/crypto-core && make clean && make && sudo make install && cd ../..

# Reinstall Python dependencies
pip install -r services/signing-service/requirements.txt
pip install -r services/biometric-service/requirements.txt
pip install -r services/face-service/requirements.txt
pip install -r services/payment-service/requirements.txt

# Restart services
# (kill existing processes and restart using commands from Manual Installation)
```

---

## Uninstallation

### Docker Method

```bash
# Stop and remove containers
docker compose down

# Remove images
docker compose down --rmi all

# Remove volumes (WARNING: deletes data)
docker compose down -v

# Remove project directory
cd .. && rm -rf aadhaar-secure-sign
```

### Manual Method

```bash
# Stop all services
pkill -f uvicorn
pkill -f node

# Remove C library
cd services/crypto-core && sudo make uninstall && cd ../..

# Remove project directory
cd .. && rm -rf aadhaar-secure-sign
```

---

## Getting Help

- **Issues**: https://github.com/yourusername/aadhaar-secure-sign/issues
- **Discussions**: https://github.com/yourusername/aadhaar-secure-sign/discussions
- **Email**: support@example.com

---

## Next Steps

After successful installation:
1. Read the [API Reference](README.md#-api-reference)
2. Review [Security Guidelines](docs/security-policy.md)
3. Try the [Web Portal](http://localhost:3000)
4. Run [Integration Tests](tests/integration_test.py)
