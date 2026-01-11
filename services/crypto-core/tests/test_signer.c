/**
 * Test program for Aadhaar Crypto Library
 */

#include <stdio.h>
#include <string.h>
#include <assert.h>
#include "aadhaar_crypto.h"

void test_sha256(void) {
    printf("Testing SHA256... ");
    
    unsigned char hash[32];
    const char *test_data = "Hello, Aadhaar!";
    
    int ret = aadhaar_hash_sha256(
        (unsigned char *)test_data,
        strlen(test_data),
        hash
    );
    
    assert(ret == AADHAAR_CRYPTO_OK);
    
    /* Print hash in hex */
    printf("Hash: ");
    for (int i = 0; i < 32; i++) {
        printf("%02x", hash[i]);
    }
    printf(" PASS\n");
}

void test_rsa_sign_verify(void) {
    printf("Testing RSA Sign/Verify... ");
    
    unsigned char signature[512];
    size_t sig_len = sizeof(signature);
    
    const char *test_data = "Document to sign for UIDAI authentication";
    
    /* Sign */
    int ret = aadhaar_sign_rsa_sha256(
        (unsigned char *)test_data,
        strlen(test_data),
        signature,
        &sig_len
    );
    assert(ret == AADHAAR_CRYPTO_OK);
    printf("Signed (%zu bytes)... ", sig_len);
    
    /* Verify */
    ret = aadhaar_verify_rsa_sha256(
        (unsigned char *)test_data,
        strlen(test_data),
        signature,
        sig_len
    );
    assert(ret == AADHAAR_CRYPTO_OK);
    printf("Verified... PASS\n");
}

void test_uidai_iterated_hash(void) {
    printf("Testing UIDAI Iterated Hash... ");
    
    unsigned char hash[32];
    const char *email = "test@example.com";
    const char *passphrase = "Lock@487";
    int iterations = 2;  /* Last digit of Aadhaar */
    
    int ret = aadhaar_uidai_iterated_hash(
        (unsigned char *)email,
        strlen(email),
        (unsigned char *)passphrase,
        strlen(passphrase),
        iterations,
        hash
    );
    
    assert(ret == AADHAAR_CRYPTO_OK);
    
    printf("Hash: ");
    for (int i = 0; i < 32; i++) {
        printf("%02x", hash[i]);
    }
    printf(" PASS\n");
}

void test_get_public_key(void) {
    printf("Testing Get Public Key PEM... ");
    
    char pem[2048];
    size_t pem_len = sizeof(pem);
    
    int ret = aadhaar_get_public_key_pem(pem, &pem_len);
    assert(ret == AADHAAR_CRYPTO_OK);
    
    assert(strstr(pem, "-----BEGIN PUBLIC KEY-----") != NULL);
    printf("Got %zu bytes... PASS\n", pem_len);
}

int main(void) {
    printf("\n=== Aadhaar Crypto Library Tests ===\n\n");
    
    /* Init */
    int ret = aadhaar_crypto_init();
    assert(ret == AADHAAR_CRYPTO_OK);
    
    /* Generate keys */
    printf("Generating RSA-2048 keypair... ");
    ret = aadhaar_generate_rsa_keypair();
    assert(ret == AADHAAR_CRYPTO_OK);
    printf("DONE\n\n");
    
    /* Run tests */
    test_sha256();
    test_rsa_sign_verify();
    test_uidai_iterated_hash();
    test_get_public_key();
    
    /* Cleanup */
    aadhaar_crypto_cleanup();
    
    printf("\n=== All tests passed! ===\n\n");
    return 0;
}
