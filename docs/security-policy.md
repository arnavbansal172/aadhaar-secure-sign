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

---
*Last Updated: 2026-01-11*
*Compliance Officer: Senior Architect*
