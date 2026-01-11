"""
FFI Wrapper for libaadhaar_crypto.so

This module provides Python bindings to the C crypto library using cffi.
"""

import os
from cffi import FFI

ffi = FFI()

# Define the C function signatures
ffi.cdef("""
    int aadhaar_crypto_init(void);
    void aadhaar_crypto_cleanup(void);
    int aadhaar_generate_rsa_keypair(void);
    
    int aadhaar_sign_rsa_sha256(
        const unsigned char *data,
        size_t data_len,
        unsigned char *sig_out,
        size_t *sig_len
    );
    
    int aadhaar_verify_rsa_sha256(
        const unsigned char *data,
        size_t data_len,
        const unsigned char *sig,
        size_t sig_len
    );
    
    int aadhaar_hash_sha256(
        const unsigned char *data,
        size_t data_len,
        unsigned char *hash_out
    );
    
    int aadhaar_uidai_iterated_hash(
        const unsigned char *data,
        size_t data_len,
        const unsigned char *passphrase,
        size_t passphrase_len,
        int iterations,
        unsigned char *hash_out
    );
    
    int aadhaar_get_public_key_pem(char *pem_out, size_t *pem_len);
""")

# Load the shared library
lib_path = os.path.join(os.path.dirname(__file__), '..', 'libaadhaar_crypto.so')
if not os.path.exists(lib_path):
    lib_path = '/usr/local/lib/libaadhaar_crypto.so'

_lib = None

def _get_lib():
    global _lib
    if _lib is None:
        _lib = ffi.dlopen(lib_path)
        _lib.aadhaar_crypto_init()
        _lib.aadhaar_generate_rsa_keypair()
    return _lib


def sign_data(data: bytes) -> bytes:
    """Sign data using RSA-SHA256 from C library."""
    lib = _get_lib()
    
    sig_buf = ffi.new("unsigned char[512]")
    sig_len = ffi.new("size_t *", 512)
    
    ret = lib.aadhaar_sign_rsa_sha256(data, len(data), sig_buf, sig_len)
    if ret != 0:
        raise RuntimeError(f"C signing failed with code {ret}")
    
    return bytes(ffi.buffer(sig_buf, sig_len[0]))


def verify_signature(data: bytes, sig: bytes) -> bool:
    """Verify an RSA-SHA256 signature."""
    lib = _get_lib()
    
    ret = lib.aadhaar_verify_rsa_sha256(data, len(data), sig, len(sig))
    return ret == 0


def hash_sha256(data: bytes) -> bytes:
    """Compute SHA-256 hash using C library."""
    lib = _get_lib()
    
    hash_buf = ffi.new("unsigned char[32]")
    ret = lib.aadhaar_hash_sha256(data, len(data), hash_buf)
    if ret != 0:
        raise RuntimeError(f"C hashing failed with code {ret}")
    
    return bytes(ffi.buffer(hash_buf, 32))


def uidai_iterated_hash(data: bytes, passphrase: bytes, iterations: int) -> bytes:
    """Compute UIDAI-style iterated hash."""
    lib = _get_lib()
    
    hash_buf = ffi.new("unsigned char[32]")
    ret = lib.aadhaar_uidai_iterated_hash(
        data, len(data),
        passphrase, len(passphrase),
        iterations,
        hash_buf
    )
    if ret != 0:
        raise RuntimeError(f"C iterated hash failed with code {ret}")
    
    return bytes(ffi.buffer(hash_buf, 32))


def get_public_key_pem() -> str:
    """Get the public key in PEM format."""
    lib = _get_lib()
    
    pem_buf = ffi.new("char[2048]")
    pem_len = ffi.new("size_t *", 2048)
    
    ret = lib.aadhaar_get_public_key_pem(pem_buf, pem_len)
    if ret != 0:
        raise RuntimeError(f"C get public key failed with code {ret}")
    
    return ffi.string(pem_buf).decode('utf-8')


def cleanup():
    """Cleanup C library resources."""
    global _lib
    if _lib is not None:
        _lib.aadhaar_crypto_cleanup()
        _lib = None
