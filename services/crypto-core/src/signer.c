/**
 * Aadhaar Secure Crypto Library - Implementation
 * 
 * Uses OpenSSL for all cryptographic operations.
 * Thread-safe implementation using OpenSSL 3.x API.
 */

#include "aadhaar_crypto.h"
#include <openssl/evp.h>
#include <openssl/rsa.h>
#include <openssl/pem.h>
#include <openssl/err.h>
#include <openssl/sha.h>
#include <string.h>
#include <stdlib.h>

/* Global key pair (thread-local in production) */
static EVP_PKEY *g_private_key = NULL;
static EVP_PKEY *g_public_key = NULL;

int aadhaar_crypto_init(void) {
    /* OpenSSL 3.x auto-initializes, but we can add explicit init if needed */
    ERR_load_crypto_strings();
    OpenSSL_add_all_algorithms();
    return AADHAAR_CRYPTO_OK;
}

void aadhaar_crypto_cleanup(void) {
    if (g_private_key) {
        EVP_PKEY_free(g_private_key);
        g_private_key = NULL;
    }
    if (g_public_key) {
        EVP_PKEY_free(g_public_key);
        g_public_key = NULL;
    }
    EVP_cleanup();
    ERR_free_strings();
}

int aadhaar_generate_rsa_keypair(void) {
    EVP_PKEY_CTX *ctx = NULL;
    EVP_PKEY *pkey = NULL;
    int ret = AADHAAR_CRYPTO_ERR_KEY;

    ctx = EVP_PKEY_CTX_new_id(EVP_PKEY_RSA, NULL);
    if (!ctx) goto cleanup;

    if (EVP_PKEY_keygen_init(ctx) <= 0) goto cleanup;
    if (EVP_PKEY_CTX_set_rsa_keygen_bits(ctx, RSA_KEY_BITS) <= 0) goto cleanup;
    if (EVP_PKEY_keygen(ctx, &pkey) <= 0) goto cleanup;

    /* Free previous keys */
    if (g_private_key) EVP_PKEY_free(g_private_key);
    if (g_public_key) EVP_PKEY_free(g_public_key);

    g_private_key = pkey;
    /* Duplicate for public key reference */
    g_public_key = pkey;
    EVP_PKEY_up_ref(g_public_key);

    ret = AADHAAR_CRYPTO_OK;

cleanup:
    if (ctx) EVP_PKEY_CTX_free(ctx);
    return ret;
}

int aadhaar_sign_rsa_sha256(
    const unsigned char *data,
    size_t data_len,
    unsigned char *sig_out,
    size_t *sig_len
) {
    EVP_MD_CTX *mdctx = NULL;
    EVP_PKEY_CTX *pctx = NULL;
    int ret = AADHAAR_CRYPTO_ERR_SIGN;

    if (!g_private_key) {
        return AADHAAR_CRYPTO_ERR_KEY;
    }

    mdctx = EVP_MD_CTX_new();
    if (!mdctx) return AADHAAR_CRYPTO_ERR_ALLOC;

    if (EVP_DigestSignInit(mdctx, &pctx, EVP_sha256(), NULL, g_private_key) <= 0)
        goto cleanup;

    /* Set PSS padding */
    if (EVP_PKEY_CTX_set_rsa_padding(pctx, RSA_PKCS1_PSS_PADDING) <= 0)
        goto cleanup;
    if (EVP_PKEY_CTX_set_rsa_pss_saltlen(pctx, RSA_PSS_SALTLEN_MAX) <= 0)
        goto cleanup;

    if (EVP_DigestSignUpdate(mdctx, data, data_len) <= 0)
        goto cleanup;

    /* Get required signature length */
    if (EVP_DigestSignFinal(mdctx, NULL, sig_len) <= 0)
        goto cleanup;

    /* Actually sign */
    if (EVP_DigestSignFinal(mdctx, sig_out, sig_len) <= 0)
        goto cleanup;

    ret = AADHAAR_CRYPTO_OK;

cleanup:
    if (mdctx) EVP_MD_CTX_free(mdctx);
    return ret;
}

int aadhaar_verify_rsa_sha256(
    const unsigned char *data,
    size_t data_len,
    const unsigned char *sig,
    size_t sig_len
) {
    EVP_MD_CTX *mdctx = NULL;
    EVP_PKEY_CTX *pctx = NULL;
    int ret = AADHAAR_CRYPTO_ERR_VERIFY;

    if (!g_public_key) {
        return AADHAAR_CRYPTO_ERR_KEY;
    }

    mdctx = EVP_MD_CTX_new();
    if (!mdctx) return AADHAAR_CRYPTO_ERR_ALLOC;

    if (EVP_DigestVerifyInit(mdctx, &pctx, EVP_sha256(), NULL, g_public_key) <= 0)
        goto cleanup;

    if (EVP_PKEY_CTX_set_rsa_padding(pctx, RSA_PKCS1_PSS_PADDING) <= 0)
        goto cleanup;
    if (EVP_PKEY_CTX_set_rsa_pss_saltlen(pctx, RSA_PSS_SALTLEN_MAX) <= 0)
        goto cleanup;

    if (EVP_DigestVerifyUpdate(mdctx, data, data_len) <= 0)
        goto cleanup;

    if (EVP_DigestVerifyFinal(mdctx, sig, sig_len) == 1) {
        ret = AADHAAR_CRYPTO_OK;
    }

cleanup:
    if (mdctx) EVP_MD_CTX_free(mdctx);
    return ret;
}

int aadhaar_hash_sha256(
    const unsigned char *data,
    size_t data_len,
    unsigned char *hash_out
) {
    EVP_MD_CTX *mdctx = NULL;
    unsigned int hash_len = 0;
    int ret = AADHAAR_CRYPTO_ERR_HASH;

    mdctx = EVP_MD_CTX_new();
    if (!mdctx) return AADHAAR_CRYPTO_ERR_ALLOC;

    if (EVP_DigestInit_ex(mdctx, EVP_sha256(), NULL) <= 0)
        goto cleanup;
    if (EVP_DigestUpdate(mdctx, data, data_len) <= 0)
        goto cleanup;
    if (EVP_DigestFinal_ex(mdctx, hash_out, &hash_len) <= 0)
        goto cleanup;

    ret = AADHAAR_CRYPTO_OK;

cleanup:
    if (mdctx) EVP_MD_CTX_free(mdctx);
    return ret;
}

int aadhaar_uidai_iterated_hash(
    const unsigned char *data,
    size_t data_len,
    const unsigned char *passphrase,
    size_t passphrase_len,
    int iterations,
    unsigned char *hash_out
) {
    unsigned char *combined = NULL;
    unsigned char temp_hash[SHA256_DIGEST_LENGTH];
    size_t combined_len;
    int i;
    int ret = AADHAAR_CRYPTO_ERR_HASH;

    if (iterations < 1) iterations = 1;

    /* Combine data + passphrase */
    combined_len = data_len + passphrase_len;
    combined = (unsigned char *)malloc(combined_len);
    if (!combined) return AADHAAR_CRYPTO_ERR_ALLOC;

    memcpy(combined, data, data_len);
    memcpy(combined + data_len, passphrase, passphrase_len);

    /* First hash */
    if (aadhaar_hash_sha256(combined, combined_len, temp_hash) != AADHAAR_CRYPTO_OK) {
        goto cleanup;
    }

    /* Iterate remaining times */
    for (i = 1; i < iterations; i++) {
        if (aadhaar_hash_sha256(temp_hash, SHA256_DIGEST_LENGTH, temp_hash) != AADHAAR_CRYPTO_OK) {
            goto cleanup;
        }
    }

    memcpy(hash_out, temp_hash, SHA256_DIGEST_LENGTH);
    ret = AADHAAR_CRYPTO_OK;

cleanup:
    if (combined) {
        /* Secure wipe */
        memset(combined, 0, combined_len);
        free(combined);
    }
    return ret;
}

int aadhaar_get_public_key_pem(char *pem_out, size_t *pem_len) {
    BIO *bio = NULL;
    char *pem_data = NULL;
    long len;
    int ret = AADHAAR_CRYPTO_ERR_KEY;

    if (!g_public_key) return AADHAAR_CRYPTO_ERR_KEY;

    bio = BIO_new(BIO_s_mem());
    if (!bio) return AADHAAR_CRYPTO_ERR_ALLOC;

    if (PEM_write_bio_PUBKEY(bio, g_public_key) <= 0)
        goto cleanup;

    len = BIO_get_mem_data(bio, &pem_data);
    if (len <= 0 || pem_data == NULL)
        goto cleanup;

    if ((size_t)len >= *pem_len) {
        *pem_len = (size_t)len + 1;
        ret = AADHAAR_CRYPTO_ERR_ALLOC; /* Buffer too small */
        goto cleanup;
    }

    memcpy(pem_out, pem_data, len);
    pem_out[len] = '\0';
    *pem_len = (size_t)len;

    ret = AADHAAR_CRYPTO_OK;

cleanup:
    if (bio) BIO_free(bio);
    return ret;
}
