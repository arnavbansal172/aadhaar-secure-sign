# Security Policy & Compliance - AadhaarSecureSign

This document outlines the security postures, standards, and incident response mechanisms for the AadhaarSecureSign platform.

## 1. Cryptographic Standards

### 1.1 Digital Signatures
-   **Algorithm**: ECDSA (Elliptic Curve Digital Signature Algorithm)
-   **Curve**: NIST P-384 (Upgrade from P-256 for Government workloads)
-   **Hashing**: SHA-384
-   **Key Management**: Keys must be ephemeral session keys generated within a Secure Context (Web Crypto API) or Hardware Security Module (HSM).

### 1.2 Data Encryption (At Rest)
-   **Algorithm**: AES-256-GCM (Galois/Counter Mode)
-   **Scope**:
    -   All Document Metadata (Title, Hash)
    -   PII (Personally Identifiable Information) in databases
    -   Identity Service Logs
-   **Key Rotation**: DEKs (Data Encryption Keys) must be rotated every 90 days.

### 1.3 Data in Transit
-   **Protocol**: TLS 1.3 (strictly enforced)
-   **Cipher Suites**: Preference for `TLS_AES_256_GCM_SHA384`
-   **Internal Traffic**: Mutual TLS (mTLS) required between microservices (e.g., Gateway -> Identity Service).

## 2. Aadhaar Compliance (UIDAI Guidelines)

### 2.1 Consent Management
-   Explicit consent must be obtained before calling any e-KYC or Authentication API.
-   Consent logs must be immutable and stored for 7 years as per regulations.

### 2.2 Biometric Handling
-   **Prohibited**: Storing raw biometric data (fingerprints/iris) on any local server or cache.
-   **Allowed**: Transient processing in memory only for the duration of the API call to CIDR.
-   **Mock Environment**: The current open-source codebase uses a **Simulation Layer**. Production deployments **MUST** replace `identity-service` with a licensed AUA/KUA adapter.

## 3. Redaction & Chain of Custody

The platform treats redaction as a **destructive but auditable event**:
-   Redacted documents are *new* cryptographic entities.
-   The system maintains a **Hash Chain**: New Hash -> Parent Hash.
-   Original signatures are *invalidated* upon redaction; the new version must be re-signed by authorized officers.

## 4. Incident Response

### 4.1 Breach Protocol
1.  **Isolate**: Disconnect the affected microservice container.
2.  **Rotate**: Immediate rotation of API Keys and Service Account Tokens.
3.  **Notify**: Alert CERT-In (India) and UIDAI within designated timeframes (usually 6 hours for critical breaches).

## 5. Production Hardening Guidelines

### 5.1 Input Validation & Sanitization
- All API endpoints must validate input against Pydantic/JSON Schema
- Aadhaar numbers must match regex: `^[2-9]{1}[0-9]{3}[0-9]{4}[0-9]{4}$`
- XML inputs must be validated against DTD/XSD before processing
- File uploads limited to 10MB, allowed types: XML, PDF only

### 5.2 Rate Limiting
| Endpoint | Limit | Window |
|----------|-------|--------|
| `/api/identity/*` | 100 req | 1 min |
| `/api/org/*` | 200 req | 1 min |
| `/api/sign/*` | 50 req | 1 min |
- Implement via Traefik middleware or application-level

### 5.3 Container Security
- Run containers as non-root user
- Enable read-only root filesystem where possible
- Use distroless or slim base images
- Scan images with Trivy/Clair before deployment

### 5.4 Secrets Management
- Never commit secrets to Git
- Use Docker secrets or external vault (HashiCorp Vault, AWS Secrets Manager)
- Rotate all tokens every 30 days

### 5.5 Monitoring & Alerting
- Health checks on all services every 30s
- Alert on: >500ms latency, >1% error rate, container restarts
- Centralized logging via ELK/Loki stack

---
*Last Updated: 2026-01-12*
*Compliance Officer: Senior Architect*
