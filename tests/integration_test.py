#!/usr/bin/env python3
"""
Integration Tests for AadhaarSecureSign Services
Run with: python -m pytest tests/ -v
"""

import requests
import base64
import json
import sys

BASE_URL = "http://localhost"

class TestResults:
    passed = 0
    failed = 0
    
def test(name, condition, message=""):
    if condition:
        print(f"✅ PASS: {name}")
        TestResults.passed += 1
    else:
        print(f"❌ FAIL: {name} - {message}")
        TestResults.failed += 1

def test_gateway_health():
    """Test that Traefik gateway is responding"""
    try:
        r = requests.get(f"{BASE_URL}", timeout=5)
        test("Gateway responds", r.status_code in [200, 404])
    except Exception as e:
        test("Gateway responds", False, str(e))

def test_identity_service():
    """Test identity service endpoints"""
    try:
        # Test verify-geo
        r = requests.post(f"{BASE_URL}/api/identity/verify-geo", 
            json={"pincode": "110001", "state": "Delhi", "district": "New Delhi"},
            timeout=5)
        test("Identity: verify-geo", r.status_code == 200)
        
        # Test auth XML endpoint
        r = requests.post(f"{BASE_URL}/api/identity/auth/xml",
            json={
                "uid": "111122223333",
                "pid_xml": '<PidData ResidentConsent="Y"/>'
            },
            timeout=5)
        test("Identity: auth/xml", r.status_code == 200, r.text if r.status_code != 200 else "")
        if r.status_code == 200:
            data = r.json()
            test("Identity: auth/xml returns status", "status" in data)
    except Exception as e:
        test("Identity service", False, str(e))

def test_org_service():
    """Test organization service endpoints"""
    try:
        # List orgs
        r = requests.get(f"{BASE_URL}/api/org/orgs", timeout=5)
        test("Org: list orgs", r.status_code == 200)
        if r.status_code == 200:
            orgs = r.json()
            test("Org: has organizations", len(orgs) > 0)
        
        # Verify employee
        r = requests.post(f"{BASE_URL}/api/org/verify-employee",
            json={"org_id": "org_supreme_court", "uid": "999999991234"},
            timeout=5)
        test("Org: verify-employee", r.status_code == 200)
        if r.status_code == 200:
            data = r.json()
            test("Org: employee verified", data.get("verified") == True)
    except Exception as e:
        test("Org service", False, str(e))

def test_signing_service():
    """Test signing service endpoints"""
    try:
        # Root endpoint
        r = requests.get(f"{BASE_URL}/api/sign/", timeout=5)
        test("Sign: root", r.status_code == 200)
        if r.status_code == 200:
            data = r.json()
            test("Sign: C crypto detected", "C-based" in data.get("message", ""))
        
        # Health check
        r = requests.get(f"{BASE_URL}/api/sign/health", timeout=5)
        test("Sign: health", r.status_code == 200)
        if r.status_code == 200:
            data = r.json()
            test("Sign: c_crypto flag", data.get("c_crypto") == True)
        
        # Sign generic content
        content = base64.b64encode(b"Hello Aadhaar!").decode()
        r = requests.post(f"{BASE_URL}/api/sign/sign/generic",
            json={"content_b64": content},
            timeout=10)
        test("Sign: generic signing", r.status_code == 200)
        if r.status_code == 200:
            data = r.json()
            test("Sign: signature returned", len(data.get("signature_b64", "")) > 100)
        
        # Get public key
        r = requests.get(f"{BASE_URL}/api/sign/public-key", timeout=5)
        test("Sign: public-key", r.status_code == 200)
        if r.status_code == 200:
            data = r.json()
            test("Sign: PEM format", "BEGIN PUBLIC KEY" in data.get("public_key_pem", ""))
    except Exception as e:
        test("Signing service", False, str(e))

def main():
    print("\n" + "="*60)
    print("🔬 AadhaarSecureSign Integration Tests")
    print("="*60 + "\n")
    
    test_gateway_health()
    print()
    
    test_identity_service()
    print()
    
    test_org_service()
    print()
    
    test_signing_service()
    
    print("\n" + "="*60)
    print(f"Results: {TestResults.passed} passed, {TestResults.failed} failed")
    print("="*60 + "\n")
    
    return 0 if TestResults.failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
