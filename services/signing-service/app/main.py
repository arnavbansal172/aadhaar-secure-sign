from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import base64
from lxml import etree
import asyncio
from concurrent.futures import ThreadPoolExecutor
import os

# Try to use C crypto library, fallback to Python if not available
USE_C_CRYPTO = False
try:
    from . import c_crypto
    USE_C_CRYPTO = True
    print("✅ Using C-based libaadhaar_crypto.so for cryptographic operations")
except Exception as e:
    print(f"⚠️ C crypto library not available, using Python fallback: {e}")
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding, rsa
    from cryptography.hazmat.primitives import serialization
    
    # Fallback Python key generation
    _py_private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    _py_public_key = _py_private_key.public_key()

app = FastAPI(title="Aadhaar Signing Service (C-Crypto)")

# --- Performance: Netty-like Event Loop Management ---
crypto_executor = ThreadPoolExecutor(max_workers=4)

# CPU-Bound Task: Sign Data (uses C library or Python fallback)
def blocking_sign_data(data: bytes) -> bytes:
    if USE_C_CRYPTO:
        return c_crypto.sign_data(data)
    else:
        return _py_private_key.sign(
            data,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
            hashes.SHA256()
        )

class SignRequest(BaseModel):
    content_b64: str
    doc_type: str = "generic"

@app.get("/")
def read_root():
    crypto_type = "C-based (libaadhaar_crypto.so)" if USE_C_CRYPTO else "Python (cryptography)"
    return {"message": f"Aadhaar Signing Service - Crypto: {crypto_type}"}

@app.get("/health")
def health_check():
    return {"status": "ok", "c_crypto": USE_C_CRYPTO}

@app.get("/public-key")
def get_public_key():
    if USE_C_CRYPTO:
        pem = c_crypto.get_public_key_pem()
    else:
        pem = _py_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode("utf-8")
    return {"public_key_pem": pem}

@app.post("/sign/generic")
async def sign_generic(req: SignRequest):
    try:
        data = base64.b64decode(req.content_b64)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid base64 content")

    # Offload CPU-intensive task to thread pool (Netty pattern)
    loop = asyncio.get_running_loop()
    signature = await loop.run_in_executor(crypto_executor, blocking_sign_data, data)
    
    sig_b64 = base64.b64encode(signature).decode("utf-8")
    
    return {
        "verified": True,
        "signature_b64": sig_b64,
        "algorithm": "SHA256withRSA"
    }

@app.post("/sign/xml")
async def sign_xml(file: UploadFile = File(...)):
    """
    Parses an uploaded XML file and adds an Enveloped Signature.
    Uses non-blocking I/O for file reading and offloads signing to thread pool.
    """
    if file.content_type not in ["application/xml", "text/xml"]:
        # Fallback check as client might send 'application/octet-stream'
        if not file.filename.endswith('.xml'):
            raise HTTPException(status_code=400, detail="Invalid file type. Must be XML.")
    
    content = await file.read()
    
    # We offload the entire XML parse + sign operation as LXML is C-based/blocking
    loop = asyncio.get_running_loop()
    signed_xml_str = await loop.run_in_executor(crypto_executor, process_xml_dsig, content)
    
    return {
        "status": "signed",
        "signed_xml": signed_xml_str
    }

def process_xml_dsig(xml_bytes: bytes) -> str:
    try:
        root = etree.fromstring(xml_bytes)
    except etree.XMLSyntaxError:
        raise ValueError("Invalid XML content")

    # 1. Canonicalize & Sign (Simplified Mock)
    data_to_sign = etree.tostring(root)
    signature = blocking_sign_data(data_to_sign)
    sig_b64 = base64.b64encode(signature).decode("utf-8")

    # 2. Append Signature Element
    ns = "http://www.w3.org/2000/09/xmldsig#"
    sig_elem = etree.Element(f"{{{ns}}}Signature", nsmap={"ds": ns})
    
    signed_info = etree.SubElement(sig_elem, f"{{{ns}}}SignedInfo")
    # Add CanonicalizationMethod (Mock)
    etree.SubElement(signed_info, f"{{{ns}}}CanonicalizationMethod", Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315")
    # Add SignatureMethod
    etree.SubElement(signed_info, f"{{{ns}}}SignatureMethod", Algorithm="http://www.w3.org/2001/04/xmldsig-more#rsa-sha256")
    
    # Payload Reference
    reference = etree.SubElement(signed_info, f"{{{ns}}}Reference", URI="")
    transforms = etree.SubElement(reference, f"{{{ns}}}Transforms")
    etree.SubElement(transforms, f"{{{ns}}}Transform", Algorithm="http://www.w3.org/2000/09/xmldsig#enveloped-signature")
    
    # Populate SignatureValue
    sig_value = etree.SubElement(sig_elem, f"{{{ns}}}SignatureValue")
    sig_value.text = sig_b64
    
    root.append(sig_elem)
    return etree.tostring(root, pretty_print=True).decode("utf-8")
