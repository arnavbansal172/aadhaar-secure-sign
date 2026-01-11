# AadhaarSecureSign (Enterprise Edition)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Infrastructure: GKE](https://img.shields.io/badge/Infrastructure-GKE%20%2F%20Docker-blue)](https://cloud.google.com/kubernetes-engine)
[![Security: AES-256](https://img.shields.io/badge/Security-AES--256-green)](https://en.wikipedia.org/wiki/Advanced_Encryption_Standard)

**AadhaarSecureSign** is an open-source, microservices-based Identity Verification and Digital Signing Platform designed for Government (G2C), Judiciary, and Enterprise use cases. It leverages the **Aadhaar Open API** framework to cryptographically link digital signatures to verified real-world identities.

---

## 🏗 System Architecture

The platform follows a **Cloud-Native Microservices** architecture, fully containerized and optimized for Kubernetes.

### Core Microservices
| Service | Function | Tech Stack |
| :--- | :--- | :--- |
| **Identity Service** | Aadhaar Validation, Biometric/OTP orchestration. | Node.js / Go |
| **Org Service** | Organization Registry, Employee Role Management. | Python (FastAPI) |
| **Signing Service** | High-security cryptographic signing (HSM Interface). | Go / Rust |
| **Document Service** | Secure storage, Metadata, Audit Logging. | Node.js |
| **Web Portal** | Unified Dashboard for Citizens and Officials. | Next.js 14 |

### Infrastructure Stack
-   **Orchestration**: Google Kubernetes Engine (GKE) / Docker Compose.
-   **Gateway**: Nginx / Traefik (TLS Termination, Rate Limiting).
-   **Storage**: PostgreSQL (Data), MinIO/GCS (Documents), Redis (Cache).
-   **Security**: HashiCorp Vault (Secrets), mTLS (Service Mesh).

---

## 🛡️ Security Posture

### 1. Data Protection
-   **At Rest**: All documents and sensitive metadata are encrypted using **AES-256-GCM**.
-   **In Transit**: Strict **TLS 1.3** enforcement for all external and internal (mTLS) traffic.

### 2. Identity Verification (UIDAI Compliance)
-   We utilize **Mock Providers** by default for development.
-   Production deployments must plug in a licensed **AUA/KUA Provider** (e.g., Setu, Zoop, or direct leased line).
-   No biometric data is stored permanently; it is transiently processed in memory.

### 3. Key Management
-   User keys are generated in **Secure Contexts** (Web Crypto API) or Hardware Security Modules (HSM).
-   The Root of Trust is the Aadhaar e-KYC timestamp and signature.

---

## 🚀 Getting Started

### Prerequisites
-   Docker & Docker Compose (v2.0+)
-   Node.js v18+ (for local dev)
-   *Optional*: Minikube or GKE Cluster

### Quick Start (Local)

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/your-org/aadhaar-secure-sign.git
    cd aadhaar-secure-sign
    ```

2.  **Run the Setup Script**
    This script checks dependencies and initializes the environment.
    ```bash
    chmod +x scripts/setup.sh
    ./scripts/setup.sh
    ```

3.  **Start Services**
    ```bash
    docker compose up -d
    ```

4.  **Access the Portal**
    -   Web Portal: `http://localhost:3000`
    -   API Documentation: `http://localhost:8080/docs`

---

## 📚 Documentation

-   [**API Reference**](./docs/api-reference.md): Swagger/OpenAPI specs for all microservices.
-   [**Security Policy**](./docs/security-policy.md): detailed encryption and compliance standards.
-   [**Deployment Guide**](./docs/deployment-gke.md): Instructions for deploying to Google Kubernetes Engine.
