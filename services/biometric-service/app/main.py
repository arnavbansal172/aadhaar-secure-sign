"""
Biometric Device Simulator Service
Simulates an L1 Registered Device for Aadhaar authentication.

Features:
- Device identity generation (unique keypair)
- Fingerprint/Iris/Face capture simulation
- PID Block encryption (AES-256-GCM + RSA session key wrapping)
- UIDAI-compliant XML generation
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Literal
import base64
import os
import hashlib
import uuid
from datetime import datetime
from lxml import etree
from Crypto.Cipher import AES
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Random import get_random_bytes
from Crypto.Hash import SHA256

app = FastAPI(title="Aadhaar Biometric Device Simulator (L1 Mock)")

# ===== Device Identity (L1 Mock) =====
# In production, this would be secured in TEE hardware
DEVICE_INFO = {
    "device_id": str(uuid.uuid4()),
    "device_code": "MANTRA.MPSTH.000",
    "model": "MPS-110S",
    "manufacturer": "MANTRA",
    "provider_id": "MANTRA_L1",
    "rd_service_version": "2.0.3",
    "certification_level": "L1"
}

# Generate device keypair (in real L1, this is in TEE)
_device_key = RSA.generate(2048)
DEVICE_PRIVATE_KEY = _device_key
DEVICE_PUBLIC_KEY = _device_key.publickey()

# Mock UIDAI public key (in production, this is obtained from UIDAI)
_uidai_key = RSA.generate(2048)
UIDAI_PUBLIC_KEY = _uidai_key.publickey()


class CaptureRequest(BaseModel):
    aadhaar_number: str
    biometric_type: Literal["FMR", "FIR", "IIR", "FACE"]  # Fingerprint Minutiae, Image, Iris, Face
    consent: bool = True
    pos_info: Optional[str] = None  # Position info (which finger, etc.)


class PIDBlock(BaseModel):
    encrypted_pid: str  # Base64 encoded
    encrypted_session_key: str  # Base64 encoded
    hmac: str  # Base64 encoded
    device_info: dict
    timestamp: str


def generate_mock_biometric(bio_type: str) -> bytes:
    """Generate mock biometric template data (ISO 19794 format simulation)"""
    if bio_type == "FMR":
        # Fingerprint Minutiae Record (mock 400 bytes)
        return get_random_bytes(400)
    elif bio_type == "FIR":
        # Fingerprint Image Record (mock JPEG-like)
        return b'\xff\xd8\xff\xe0' + get_random_bytes(5000) + b'\xff\xd9'
    elif bio_type == "IIR":
        # Iris Image Record (mock JPEG2000-like)
        return b'\x00\x00\x00\x0c\x6a\x50' + get_random_bytes(3000)
    elif bio_type == "FACE":
        # Face photo (mock JPEG)
        return b'\xff\xd8\xff\xe0' + get_random_bytes(10000) + b'\xff\xd9'
    return get_random_bytes(256)


def encrypt_pid_block(pid_data: bytes, aadhaar: str) -> PIDBlock:
    """
    Encrypt PID block per UIDAI specification:
    1. Generate random AES-256 session key
    2. Encrypt biometric data with AES-256-GCM
    3. Encrypt session key with UIDAI's RSA public key (OAEP)
    4. Generate HMAC for integrity
    """
    # 1. Generate session key (256-bit)
    session_key = get_random_bytes(32)
    
    # 2. Generate IV/Nonce for GCM (12 bytes recommended)
    nonce = get_random_bytes(12)
    
    # 3. Encrypt biometric data with AES-256-GCM
    cipher = AES.new(session_key, AES.MODE_GCM, nonce=nonce)
    
    # Add AAD (Additional Authenticated Data) - Aadhaar hash
    aadhaar_hash = hashlib.sha256(aadhaar.encode()).digest()
    cipher.update(aadhaar_hash)
    
    ciphertext, tag = cipher.encrypt_and_digest(pid_data)
    
    # Combine nonce + ciphertext + tag
    encrypted_pid = nonce + ciphertext + tag
    
    # 4. Encrypt session key with UIDAI's RSA public key
    rsa_cipher = PKCS1_OAEP.new(UIDAI_PUBLIC_KEY, hashAlgo=SHA256)
    encrypted_session_key = rsa_cipher.encrypt(session_key)
    
    # 5. Generate HMAC (using device key for signing)
    hmac_data = hashlib.sha256(encrypted_pid + encrypted_session_key).digest()
    
    timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")
    
    return PIDBlock(
        encrypted_pid=base64.b64encode(encrypted_pid).decode(),
        encrypted_session_key=base64.b64encode(encrypted_session_key).decode(),
        hmac=base64.b64encode(hmac_data).decode(),
        device_info=DEVICE_INFO,
        timestamp=timestamp
    )


def generate_pid_xml(pid_block: PIDBlock, aadhaar: str, bio_type: str) -> str:
    """Generate UIDAI-compliant PID block XML"""
    ns = "http://www.uidai.gov.in/authentication/uid-auth-request-data/2.0"
    
    root = etree.Element("PidData", nsmap={None: ns})
    
    # Device Info element
    resp = etree.SubElement(root, "Resp", 
        errCode="0",
        errInfo="Success",
        fCount="1" if bio_type in ["FMR", "FIR"] else "0",
        iCount="1" if bio_type == "IIR" else "0",
        pCount="1" if bio_type == "FACE" else "0",
        ts=pid_block.timestamp
    )
    
    # DeviceInfo
    device_info = etree.SubElement(root, "DeviceInfo",
        dc=pid_block.device_info["device_code"],
        dpId=pid_block.device_info["provider_id"],
        mc=pid_block.device_info["model"],
        mi=pid_block.device_info["manufacturer"],
        rdsId=pid_block.device_info["rd_service_version"],
        rdsVer=pid_block.device_info["rd_service_version"]
    )
    
    # Skey (Session Key encrypted with UIDAI public key)
    skey = etree.SubElement(root, "Skey", ci="20260101")
    skey.text = pid_block.encrypted_session_key
    
    # Hmac
    hmac_elem = etree.SubElement(root, "Hmac")
    hmac_elem.text = pid_block.hmac
    
    # Data (encrypted PID)
    data = etree.SubElement(root, "Data", type="X")
    data.text = pid_block.encrypted_pid
    
    return etree.tostring(root, pretty_print=True, xml_declaration=True, encoding="UTF-8").decode()


@app.get("/")
def root():
    return {
        "message": "Aadhaar Biometric Device Simulator (L1 Mock)",
        "device_id": DEVICE_INFO["device_id"],
        "certification_level": DEVICE_INFO["certification_level"]
    }


@app.get("/health")
def health():
    return {"status": "ok", "device_ready": True}


@app.get("/device/info")
def get_device_info():
    """Return device identity and RD service info"""
    return {
        "deviceInfo": DEVICE_INFO,
        "publicKey": base64.b64encode(DEVICE_PUBLIC_KEY.export_key()).decode(),
        "status": "READY"
    }


@app.post("/capture/fingerprint")
async def capture_fingerprint(req: CaptureRequest):
    """Capture fingerprint and return encrypted PID block"""
    if not req.consent:
        raise HTTPException(status_code=400, detail="Resident consent is required")
    
    if len(req.aadhaar_number) != 12 or not req.aadhaar_number.isdigit():
        raise HTTPException(status_code=400, detail="Invalid Aadhaar number format")
    
    # Generate mock fingerprint template
    bio_data = generate_mock_biometric(req.biometric_type)
    
    # Encrypt into PID block
    pid_block = encrypt_pid_block(bio_data, req.aadhaar_number)
    
    # Generate XML
    pid_xml = generate_pid_xml(pid_block, req.aadhaar_number, req.biometric_type)
    
    return {
        "status": "SUCCESS",
        "pid_block": pid_block.dict(),
        "pid_xml": pid_xml,
        "quality_score": 85  # Mock quality score (0-100)
    }


@app.post("/capture/iris")
async def capture_iris(req: CaptureRequest):
    """Capture iris and return encrypted PID block"""
    if not req.consent:
        raise HTTPException(status_code=400, detail="Resident consent is required")
    
    req.biometric_type = "IIR"
    bio_data = generate_mock_biometric("IIR")
    pid_block = encrypt_pid_block(bio_data, req.aadhaar_number)
    pid_xml = generate_pid_xml(pid_block, req.aadhaar_number, "IIR")
    
    return {
        "status": "SUCCESS",
        "pid_block": pid_block.dict(),
        "pid_xml": pid_xml,
        "quality_score": 90
    }


@app.post("/capture/face")
async def capture_face(req: CaptureRequest):
    """Capture face photo and return encrypted PID block"""
    if not req.consent:
        raise HTTPException(status_code=400, detail="Resident consent is required")
    
    req.biometric_type = "FACE"
    bio_data = generate_mock_biometric("FACE")
    pid_block = encrypt_pid_block(bio_data, req.aadhaar_number)
    pid_xml = generate_pid_xml(pid_block, req.aadhaar_number, "FACE")
    
    return {
        "status": "SUCCESS",
        "pid_block": pid_block.dict(),
        "pid_xml": pid_xml,
        "quality_score": 88,
        "liveness_passed": True  # Mock liveness check
    }
