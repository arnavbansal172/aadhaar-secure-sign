# AadhaarSecureSign

**Enterprise-Grade Aadhaar Authentication & Document Signing Platform**

A comprehensive microservices-based platform for secure document signing with Aadhaar biometric verification, face authentication, and Indian payment gateway integration.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Docker](https://img.shields.io/badge/docker-ready-brightgreen.svg)
![Status](https://img.shields.io/badge/status-production--ready-success.svg)

---

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Prerequisites](#-prerequisites)
- [Quick Start](#-quick-start)
- [Services Overview](#-services-overview)
- [API Reference](#-api-reference)
- [Configuration](#-configuration)
- [Testing](#-testing)
- [Security](#-security)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)

---

## ✨ Features

### Core Capabilities
- **🔐 Aadhaar Authentication** - Demographic, OTP, and biometric verification
- **📝 Document Signing** - RSA-SHA256 digital signatures with C crypto library
- **👤 Face Verification** - Liveness detection with OpenCV
- **💳 Payment Gateway** - UPI and RuPay card support (India only)
- **🏢 Organization Management** - Multi-tenant employee verification

### Security Features
- AES-256-GCM encryption for biometric data (PID blocks)
- L1 Registered Device simulation with TEE-like security
- Non-blocking I/O for high-performance crypto operations
- Traefik gateway with TLS support

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Traefik Gateway                          │
│                         (Port 80/443)                           │
└─────────────────────────────────────────────────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        │           │           │           │           │
        ▼           ▼           ▼           ▼           ▼
  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
  │ Identity │ │   Org    │ │ Signing  │ │Biometric │ │  Face    │
  │ Service  │ │ Service  │ │ Service  │ │ Service  │ │ Service  │
  │ (Node)   │ │ (Python) │ │ (Python) │ │ (Python) │ │ (Python) │
  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘
        │                         │
        │                         ▼
        │                   ┌──────────┐
        │                   │  C Crypto│
        │                   │  Library │
        │                   └──────────┘
        ▼
  ┌──────────┐              ┌──────────┐
  │PostgreSQL│              │ Payment  │
  │    DB    │              │ Service  │
  └──────────┘              └──────────┘
```

---

## 📦 Prerequisites

### Required Software

| Software | Minimum Version | Download |
|----------|----------------|----------|
| Docker | 24.0+ | [docker.com](https://docker.com) |
| Docker Compose | 2.20+ | Included with Docker Desktop |
| Git | 2.30+ | [git-scm.com](https://git-scm.com) |

### Optional (for local development)

| Software | Version | Purpose |
|----------|---------|---------|
| Node.js | 18+ | identity-service development |
| Python | 3.11+ | Backend services development |
| GCC | 12+ | C crypto library compilation |
| OpenSSL | 3.0+ | Cryptographic operations |

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/aadhaar-secure-sign.git
cd aadhaar-secure-sign
```

### 2. Run Setup Script

```bash
chmod +x setup.sh
./setup.sh
```

This script will:
- Check for required dependencies
- Create necessary directories
- Initialize configuration files

### 3. Start All Services

```bash
docker compose up -d --build
```

Wait 2-3 minutes for all services to initialize.

### 4. Verify Installation

```bash
# Run health check
./scripts/health_check.sh

# Run integration tests
python3 tests/integration_test.py
```

### 5. Access the Platform

| Service | URL |
|---------|-----|
| Web Portal | http://localhost:3000 |
| API Gateway | http://localhost |
| Traefik Dashboard | http://localhost:8080 |

---

## 🔧 Services Overview

### Identity Service (Port 3001)
**Purpose**: Aadhaar verification and authentication

```bash
# Verify geographic location
curl -X POST http://localhost/api/identity/verify-geo \
  -H "Content-Type: application/json" \
  -d '{"pincode": "110001", "state": "Delhi", "district": "New Delhi"}'

# XML-based authentication (UIDAI format)
curl -X POST http://localhost/api/identity/auth/xml \
  -H "Content-Type: application/json" \
  -d '{"uid": "111122223333", "pid_xml": "<PidData ResidentConsent=\"Y\"/>"}'
```

### Org Service (Port 8000)
**Purpose**: Organization and employee management

```bash
# List organizations
curl http://localhost/api/org/orgs

# Verify employee
curl -X POST http://localhost/api/org/verify-employee \
  -H "Content-Type: application/json" \
  -d '{"org_id": "org_supreme_court", "uid": "999999991234"}'
```

### Signing Service (Port 8001)
**Purpose**: Digital document signing with C crypto library

```bash
# Check C crypto status
curl http://localhost/api/sign/health

# Sign document
curl -X POST http://localhost/api/sign/sign/generic \
  -H "Content-Type: application/json" \
  -d '{"content_b64": "SGVsbG8gQWFkaGFhciE="}'

# Get public key
curl http://localhost/api/sign/public-key
```

### Biometric Service (Port 8002)
**Purpose**: L1 device simulation with PID block encryption

```bash
# Get device info
curl http://localhost/api/biometric/device/info

# Capture fingerprint
curl -X POST http://localhost/api/biometric/capture/fingerprint \
  -H "Content-Type: application/json" \
  -d '{"aadhaar_number": "111122223333", "biometric_type": "FMR", "consent": true}'

# Capture face
curl -X POST http://localhost/api/biometric/capture/face \
  -H "Content-Type: application/json" \
  -d '{"aadhaar_number": "111122223333", "biometric_type": "FACE", "consent": true}'
```

### Face Service (Port 8003)
**Purpose**: Face verification with liveness detection

```bash
# Verify face (upload image)
curl -X POST http://localhost/api/face/verify \
  -F "aadhaar_number=111122223333" \
  -F "face_image=@/path/to/face.jpg"

# Passive liveness (upload 3+ frames)
curl -X POST http://localhost/api/face/liveness/passive \
  -F "frames=@frame1.jpg" \
  -F "frames=@frame2.jpg" \
  -F "frames=@frame3.jpg"
```

### Payment Service (Port 8004)
**Purpose**: UPI and RuPay payment processing

```bash
# Create UPI order
curl -X POST http://localhost/api/payment/upi/create-order \
  -H "Content-Type: application/json" \
  -d '{"amount": 100.00, "purpose": "Document Signing Fee"}'

# Initiate RuPay payment
curl -X POST http://localhost/api/payment/rupay/initiate-auth \
  -H "Content-Type: application/json" \
  -d '{"card_number": "6074820000000000", "expiry_month": "12", "expiry_year": "2028", "cvv": "123", "amount": 100.00}'

# Complete with OTP (test: 123456)
curl -X POST http://localhost/api/payment/rupay/complete-auth \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": "TXN_RP_XXXXX", "otp": "123456"}'
```

---

## 📚 API Reference

### Authentication Flow

```
1. User enters Aadhaar number
2. Biometric capture (fingerprint/iris/face)
3. PID block encrypted with AES-256-GCM
4. Face liveness verification
5. Payment processing (UPI/RuPay)
6. Document signing with RSA-SHA256
```

### Test Data

| Type | Value | Description |
|------|-------|-------------|
| Test Aadhaar | `111122223333` | Valid test Aadhaar number |
| Test Aadhaar | `999999991234` | Alternative test number |
| UPI Success | `success@upi` | Simulates successful payment |
| UPI Failure | `failure@upi` | Simulates failed payment |
| RuPay Card | `6074820000000000` | Test debit card |
| RuPay Credit | `6074821300000000` | Test credit card |
| OTP Success | `123456` | Always succeeds |
| OTP Failure | `000000` | Always fails |

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Database
POSTGRES_USER=admin
POSTGRES_PASSWORD=securepassword
POSTGRES_DB=aadhaar_platform

# Gateway
TRAEFIK_DASHBOARD=true
TRAEFIK_LOG_LEVEL=INFO

# Services
SIGNING_SERVICE_PORT=8001
BIOMETRIC_SERVICE_PORT=8002
FACE_SERVICE_PORT=8003
PAYMENT_SERVICE_PORT=8004

# Payment (Sandbox)
PAYMENT_MODE=SANDBOX
RAZORPAY_KEY_ID=your_test_key
RAZORPAY_KEY_SECRET=your_test_secret
```

### Docker Compose Profiles

```bash
# Development mode (all services)
docker compose --profile dev up -d

# Production mode (optimized)
docker compose --profile prod up -d

# Minimal (core services only)
docker compose up -d identity-service signing-service gateway
```

---

## 🧪 Testing

### Run All Tests

```bash
# Integration tests
python3 tests/integration_test.py

# Health check
./scripts/health_check.sh
```

### Expected Output

```
============================================================
🔬 AadhaarSecureSign Integration Tests
============================================================

✅ PASS: Gateway responds
✅ PASS: Identity: verify-geo
✅ PASS: Identity: auth/xml
✅ PASS: Org: list orgs
✅ PASS: Sign: C crypto detected
✅ PASS: Sign: generic signing

============================================================
Results: 16 passed, 0 failed
============================================================
```

---

## 🔒 Security

### Encryption Standards

| Data Type | Algorithm | Key Size |
|-----------|-----------|----------|
| Biometric PID | AES-256-GCM | 256-bit |
| Session Key Wrap | RSA-OAEP | 2048-bit |
| Document Signing | RSA-SHA256-PSS | 2048-bit |
| Data at Rest | AES-256-GCM | 256-bit |

### Security Best Practices

1. **Never commit secrets** - Use Docker secrets or environment variables
2. **Rotate keys regularly** - Session keys every request, API keys every 30 days
3. **Enable TLS** - Configure Traefik with Let's Encrypt for production
4. **Network isolation** - Services communicate only via internal Docker network

See [docs/security-policy.md](docs/security-policy.md) for full security guidelines.

---

## 🔧 Troubleshooting

### Common Issues

**Services not starting?**
```bash
# Check container logs
docker compose logs -f [service-name]

# Restart all services
docker compose down && docker compose up -d --build
```

**Port conflicts?**
```bash
# Find process using port
lsof -i :8001

# Kill process or change port in docker-compose.yml
```

**C crypto library not loading?**
```bash
# Rebuild signing service
docker compose up -d --build signing-service

# Check if libaadhaar_crypto.so exists
docker exec aadhaar-secure-sign-signing-service-1 ls -la /app/app/
```

**Database connection issues?**
```bash
# Restart database
docker compose restart db

# Check database logs
docker compose logs db
```

---

## 📁 Project Structure

```
aadhaar-secure-sign/
├── services/
│   ├── identity-service/     # Node.js Aadhaar verification
│   ├── org-service/          # Python org management
│   ├── signing-service/      # Python + C crypto signing
│   ├── biometric-service/    # Python L1 device simulator
│   ├── face-service/         # Python OpenCV liveness
│   ├── payment-service/      # Python UPI/RuPay gateway
│   ├── crypto-core/          # C OpenSSL library
│   └── web-portal/           # Next.js frontend
├── docs/
│   ├── security-policy.md
│   └── uidai-netty-research.md
├── tests/
│   └── integration_test.py
├── scripts/
│   └── health_check.sh
├── docker-compose.yml
├── setup.sh
└── README.md
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## ⚠️ Disclaimer

This is a **demonstration/educational platform**. For production use with real Aadhaar data:
- Register as an AUA (Authentication User Agency) with UIDAI
- Obtain licensed biometric devices (L1 certified)
- Integrate with official UIDAI sandbox/production APIs
- Comply with all Aadhaar Act 2016 regulations

---

**Built with ❤️ for secure digital India**
