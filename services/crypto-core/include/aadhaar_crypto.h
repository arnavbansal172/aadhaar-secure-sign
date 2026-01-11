/**
 * Aadhaar Secure Crypto Library - Header
 * 
 * High-security cryptographic functions implemented in C using OpenSSL.
 * Designed for FFI integration with Python (cffi) and Node.js (ffi-napi).
 * 
 * Compliant with UIDAI XML-DSig and PID Block specifications.
 */

#ifndef AADHAAR_CRYPTO_H
#define AADHAAR_CRYPTO_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Error codes */
#define AADHAAR_CRYPTO_OK           0
#define AADHAAR_CRYPTO_ERR_INIT    -1
#define AADHAAR_CRYPTO_ERR_KEY     -2
#define AADHAAR_CRYPTO_ERR_SIGN    -3
#define AADHAAR_CRYPTO_ERR_VERIFY  -4
#define AADHAAR_CRYPTO_ERR_HASH    -5
#define AADHAAR_CRYPTO_ERR_ALLOC   -6

/* Key sizes */
#define RSA_KEY_BITS 2048
#define SHA256_DIGEST_LENGTH 32

/**
 * Initialize the crypto library. Must be called once at startup.
 * Returns AADHAAR_CRYPTO_OK on success.
 */
int aadhaar_crypto_init(void);

/**
 * Cleanup resources. Call before program exit.
 */
void aadhaar_crypto_cleanup(void);

/**
 * Generate a new RSA key pair (in memory).
 * Returns AADHAAR_CRYPTO_OK on success.
 */
int aadhaar_generate_rsa_keypair(void);

/**
 * Sign data using RSA-SHA256 (PSS padding).
 * 
 * @param data       Input data to sign
 * @param data_len   Length of input data
 * @param sig_out    Output buffer for signature (caller allocated)
 * @param sig_len    In/Out: size of buffer / actual signature length
 * @return AADHAAR_CRYPTO_OK on success
 */
int aadhaar_sign_rsa_sha256(
    const unsigned char *data,
    size_t data_len,
    unsigned char *sig_out,
    size_t *sig_len
);

/**
 * Verify an RSA-SHA256 signature.
 * 
 * @param data       Original data
 * @param data_len   Length of data
 * @param sig        Signature to verify
 * @param sig_len    Length of signature
 * @return AADHAAR_CRYPTO_OK if valid, error code otherwise
 */
int aadhaar_verify_rsa_sha256(
    const unsigned char *data,
    size_t data_len,
    const unsigned char *sig,
    size_t sig_len
);

/**
 * Compute SHA-256 hash.
 * 
 * @param data       Input data
 * @param data_len   Length of input
 * @param hash_out   Output buffer (must be at least 32 bytes)
 * @return AADHAAR_CRYPTO_OK on success
 */
int aadhaar_hash_sha256(
    const unsigned char *data,
    size_t data_len,
    unsigned char *hash_out
);

/**
 * UIDAI Iterated Hash (for Mobile/Email in Offline e-KYC).
 * 
 * Implements: SHA256(SHA256(data + passphrase)) iterated N times.
 * N = last digit of Aadhaar number (minimum 1 if 0).
 * 
 * @param data          Input data (email or phone)
 * @param data_len      Length of data
 * @param passphrase    Share phrase
 * @param passphrase_len Length of passphrase
 * @param iterations    Number of iterations (derived from Aadhaar last digit)
 * @param hash_out      Output buffer (32 bytes)
 * @return AADHAAR_CRYPTO_OK on success
 */
int aadhaar_uidai_iterated_hash(
    const unsigned char *data,
    size_t data_len,
    const unsigned char *passphrase,
    size_t passphrase_len,
    int iterations,
    unsigned char *hash_out
);

/**
 * Get the public key in PEM format.
 * 
 * @param pem_out      Output buffer (caller allocated)
 * @param pem_len      In/Out: buffer size / actual length
 * @return AADHAAR_CRYPTO_OK on success
 */
int aadhaar_get_public_key_pem(char *pem_out, size_t *pem_len);

#ifdef __cplusplus
}
#endif

#endif /* AADHAAR_CRYPTO_H */
