"""
Payment Gateway Service - UPI & RuPay Only
India-specific payment integration for Aadhaar signing platform.

Features:
- UPI Payment (Web Collect, QR Code)
- RuPay Debit/Credit Card (PaySecure OTP flow)
- Transaction management
- Webhook handling for payment confirmation

Note: This is a SANDBOX simulation. For production, integrate with:
- Razorpay (https://razorpay.com)
- PhonePe (https://phonepe.com/business)
- NPCI direct (for licensed entities)
"""

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime
import uuid
import hashlib
import base64

app = FastAPI(title="AadhaarSecureSign Payment Gateway (UPI + RuPay)")

# ===== Mock Transaction Database =====
TRANSACTIONS = {}

# ===== Test Credentials (Sandbox) =====
SANDBOX_CONFIG = {
    "mode": "SANDBOX",
    "merchant_id": "AADHAAR_SIGN_001",
    "upi_vpa": "aadharsign@ybl",
    "supported_methods": ["UPI", "RUPAY_DEBIT", "RUPAY_CREDIT"]
}

# Test UPI IDs (Razorpay sandbox style)
TEST_UPI_IDS = {
    "success@upi": "SUCCESS",
    "failure@upi": "FAILURE",
    "pending@upi": "PENDING"
}

# Test RuPay Cards
TEST_RUPAY_CARDS = {
    "6074820000000000": {"type": "DEBIT", "bank": "SBI", "valid": True},
    "6074821300000000": {"type": "CREDIT", "bank": "HDFC", "valid": True},
    "6074820000000001": {"type": "DEBIT", "bank": "PNB", "valid": False}  # Declined
}


class UPIOrderRequest(BaseModel):
    amount: float = Field(gt=0, description="Amount in INR")
    purpose: str = Field(default="Document Signing Fee")
    payer_vpa: Optional[str] = None  # Customer's UPI ID
    order_id: Optional[str] = None


class UPIOrderResponse(BaseModel):
    order_id: str
    transaction_id: str
    amount: float
    qr_code_data: str  # UPI deep link / QR data
    upi_collect_url: str
    expires_at: str
    status: str


class RuPayAuthRequest(BaseModel):
    card_number: str = Field(min_length=16, max_length=16)
    expiry_month: str = Field(min_length=2, max_length=2)
    expiry_year: str = Field(min_length=2, max_length=4)
    cvv: str = Field(min_length=3, max_length=3)
    amount: float = Field(gt=0)
    purpose: str = Field(default="Document Signing Fee")


class RuPayOTPRequest(BaseModel):
    transaction_id: str
    otp: str = Field(min_length=4, max_length=6)


class PaymentVerifyRequest(BaseModel):
    transaction_id: str


class TransactionStatus(BaseModel):
    transaction_id: str
    order_id: str
    amount: float
    method: str
    status: Literal["PENDING", "SUCCESS", "FAILED", "EXPIRED"]
    created_at: str
    completed_at: Optional[str] = None
    message: str


def generate_upi_qr_data(amount: float, order_id: str) -> str:
    """Generate UPI deep link for QR code"""
    merchant_vpa = SANDBOX_CONFIG["upi_vpa"]
    merchant_name = "AadhaarSecureSign"
    
    # UPI deep link format
    upi_link = f"upi://pay?pa={merchant_vpa}&pn={merchant_name}&am={amount}&cu=INR&tn=Order_{order_id}"
    return upi_link


def verify_rupay_card(card_number: str) -> dict:
    """Verify RuPay card (mock)"""
    # Check if card is in test database
    card_info = TEST_RUPAY_CARDS.get(card_number)
    
    if not card_info:
        # Check if it's a valid RuPay BIN (starts with 60, 65, 81, 82)
        if card_number[:2] in ["60", "65", "81", "82"]:
            return {"type": "UNKNOWN", "bank": "UNKNOWN", "valid": True}
        return {"type": "INVALID", "bank": None, "valid": False}
    
    return card_info


@app.get("/")
def root():
    return {
        "message": "AadhaarSecureSign Payment Gateway",
        "mode": SANDBOX_CONFIG["mode"],
        "supported_methods": SANDBOX_CONFIG["supported_methods"]
    }


@app.get("/health")
def health():
    return {"status": "ok", "mode": SANDBOX_CONFIG["mode"]}


# ===== UPI Endpoints =====

@app.post("/upi/create-order", response_model=UPIOrderResponse)
async def create_upi_order(req: UPIOrderRequest):
    """Create a UPI payment order (Web Collect / QR)"""
    
    order_id = req.order_id or f"ORD_{uuid.uuid4().hex[:12].upper()}"
    transaction_id = f"TXN_{uuid.uuid4().hex[:16].upper()}"
    
    qr_data = generate_upi_qr_data(req.amount, order_id)
    
    # Store transaction
    transaction = {
        "transaction_id": transaction_id,
        "order_id": order_id,
        "amount": req.amount,
        "method": "UPI",
        "purpose": req.purpose,
        "payer_vpa": req.payer_vpa,
        "status": "PENDING",
        "created_at": datetime.utcnow().isoformat(),
        "completed_at": None
    }
    TRANSACTIONS[transaction_id] = transaction
    
    return UPIOrderResponse(
        order_id=order_id,
        transaction_id=transaction_id,
        amount=req.amount,
        qr_code_data=qr_data,
        upi_collect_url=f"/upi/pay/{transaction_id}",
        expires_at=(datetime.utcnow().replace(minute=datetime.utcnow().minute + 15)).isoformat(),
        status="PENDING"
    )


@app.post("/upi/verify-payment")
async def verify_upi_payment(req: PaymentVerifyRequest):
    """Verify UPI payment status"""
    
    txn = TRANSACTIONS.get(req.transaction_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Mock verification based on payer VPA
    payer_vpa = txn.get("payer_vpa", "")
    
    if payer_vpa in TEST_UPI_IDS:
        status = TEST_UPI_IDS[payer_vpa]
    else:
        # Default to success for demo
        status = "SUCCESS"
    
    txn["status"] = status
    if status == "SUCCESS":
        txn["completed_at"] = datetime.utcnow().isoformat()
    
    return TransactionStatus(
        transaction_id=txn["transaction_id"],
        order_id=txn["order_id"],
        amount=txn["amount"],
        method=txn["method"],
        status=status,
        created_at=txn["created_at"],
        completed_at=txn.get("completed_at"),
        message="Payment successful" if status == "SUCCESS" else f"Payment {status.lower()}"
    )


# ===== RuPay Card Endpoints =====

@app.post("/rupay/initiate-auth")
async def initiate_rupay_auth(req: RuPayAuthRequest):
    """Initiate RuPay PaySecure authentication flow"""
    
    # Verify card
    card_info = verify_rupay_card(req.card_number)
    
    if not card_info["valid"]:
        raise HTTPException(status_code=400, detail="Invalid or unsupported card")
    
    transaction_id = f"TXN_RP_{uuid.uuid4().hex[:12].upper()}"
    
    # Store transaction with OTP pending
    transaction = {
        "transaction_id": transaction_id,
        "order_id": f"ORD_{uuid.uuid4().hex[:8].upper()}",
        "amount": req.amount,
        "method": f"RUPAY_{card_info['type']}",
        "purpose": req.purpose,
        "card_last4": req.card_number[-4:],
        "bank": card_info["bank"],
        "status": "OTP_PENDING",
        "otp_sent": True,
        "created_at": datetime.utcnow().isoformat(),
        "completed_at": None
    }
    TRANSACTIONS[transaction_id] = transaction
    
    return {
        "transaction_id": transaction_id,
        "status": "OTP_PENDING",
        "card_type": card_info["type"],
        "card_last4": req.card_number[-4:],
        "bank": card_info["bank"],
        "message": "OTP sent to registered mobile number",
        "otp_hint": "Enter 123456 for test success, 000000 for failure"
    }


@app.post("/rupay/complete-auth")
async def complete_rupay_auth(req: RuPayOTPRequest):
    """Complete RuPay PaySecure with OTP verification"""
    
    txn = TRANSACTIONS.get(req.transaction_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    if txn["status"] != "OTP_PENDING":
        raise HTTPException(status_code=400, detail=f"Invalid transaction state: {txn['status']}")
    
    # Mock OTP verification
    if req.otp == "123456":
        txn["status"] = "SUCCESS"
        txn["completed_at"] = datetime.utcnow().isoformat()
        message = "Payment successful"
    elif req.otp == "000000":
        txn["status"] = "FAILED"
        message = "OTP verification failed"
    else:
        # Accept any 6-digit OTP for demo
        if len(req.otp) == 6 and req.otp.isdigit():
            txn["status"] = "SUCCESS"
            txn["completed_at"] = datetime.utcnow().isoformat()
            message = "Payment successful"
        else:
            txn["status"] = "FAILED"
            message = "Invalid OTP format"
    
    return TransactionStatus(
        transaction_id=txn["transaction_id"],
        order_id=txn["order_id"],
        amount=txn["amount"],
        method=txn["method"],
        status=txn["status"],
        created_at=txn["created_at"],
        completed_at=txn.get("completed_at"),
        message=message
    )


# ===== Transaction Management =====

@app.get("/transactions/{transaction_id}")
async def get_transaction(transaction_id: str):
    """Get transaction details"""
    
    txn = TRANSACTIONS.get(transaction_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return TransactionStatus(
        transaction_id=txn["transaction_id"],
        order_id=txn["order_id"],
        amount=txn["amount"],
        method=txn["method"],
        status=txn["status"],
        created_at=txn["created_at"],
        completed_at=txn.get("completed_at"),
        message=f"Transaction {txn['status'].lower()}"
    )


@app.post("/webhook/payment")
async def payment_webhook(request: Request):
    """Handle payment gateway webhooks (Razorpay/PhonePe style)"""
    
    body = await request.json()
    
    # In production, verify webhook signature here
    event = body.get("event", "unknown")
    payload = body.get("payload", {})
    
    print(f"Webhook received: {event}")
    print(f"Payload: {payload}")
    
    return {"status": "ok", "event_received": event}
