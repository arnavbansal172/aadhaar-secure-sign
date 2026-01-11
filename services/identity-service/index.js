const express = require('express');
const crypto = require('crypto');
const path = require('path');
const app = express();
const PORT = process.env.PORT || 3001;

app.use(express.json());

// Mock Database of Valid Residents
const RESIDENT_DB = {
    "111122223333": { name: "Ramesh Gupta", state: "Delhi", dob: "1980-01-01" },
    "999988887777": { name: "Justice A.K. Sikri", state: "Delhi", dob: "1960-05-15", designations: ["Judge", "Supreme Court"] }
};

// 1. Verify Aadhaar Number
app.post('/verify-uid', (req, res) => {
    const { uid } = req.body;
    if (RESIDENT_DB[uid]) {
        return res.json({ valid: true, timestamp: new Date().toISOString() });
    }
    return res.status(404).json({ valid: false, error: "UID not found" });
});

// 2. Generate Auth Token (Simulates Biometric/OTP Success)
app.post('/authenticate', (req, res) => {
    const { uid, otp } = req.body;

    // In production, this would call UIDAI AUA API
    if (RESIDENT_DB[uid] && otp === "123456") {
        const payload = {
            sub: uid,
            ...RESIDENT_DB[uid],
            iat: Date.now()
        };
        // Sign with a local private key (Ed25519 or similar)
        // For mock, we just return the payload
        return res.json({
            success: true,
            token: Buffer.from(JSON.stringify(payload)).toString('base64')
        });
    }
    return res.status(401).json({ success: false, error: "Authentication Failed" });
});

// 3. Location Verification (New)
const locationVerifier = require('./lib/location-verifier');

// Initialize with a dataset (Mapping only requires one valid CSV)
// In production, we would merge all of them.
// Initialize with a dataset
// Default to relative path for local node, but override with ENV in Docker
const DATASET_PATH = process.env.DATASET_PATH || path.join(__dirname, '../../docs/api_data_aadhar_demographic/api_data_aadhar_demographic_0_500000.csv');
locationVerifier.loadData(DATASET_PATH);

// Prefix routes with /api/identity so Traefik can strip/route correctly if needed,
// OR we rely on Traefik PathPrefix stripping. 
// For simplicity, let's keep paths simple and rely on Traefik.
app.post('/verify-geo', (req, res) => {
    const { pincode, state, district } = req.body;

    if (!pincode || !state || !district) {
        return res.status(400).json({ valid: false, error: "Missing parameters" });
    }

    const result = locationVerifier.verify(pincode, state, district);
    return res.json(result);
});

// 4. UIDAI XML Authentication Simulation (PID Block)
// This mimics receiving an encrypted PID block (in XML format) and authenticating.
// Real UIDAI uses XML extensively.
app.post('/auth/xml', (req, res) => {
    // In a real scenario, this would be a raw XML body or a multipart. 
    // To simplify this mock, we accept a JSON with a 'pid_xml' string field.
    const { uid, pid_xml } = req.body;

    if (!uid || !pid_xml) {
        return res.status(400).json({ status: "n", error: "Missing UID or PID block" });
    }

    // Mock Validation: Check if XML contains "MC" (Resident Consent)
    if (!pid_xml.includes('ResidentConsent="Y"')) {
        return res.status(200).json({ status: "n", error: "Resident Consent Missing" });
    }

    if (RESIDENT_DB[uid]) {
        // Successful Auth
        return res.json({
            status: "y",
            auth_code: crypto.randomBytes(8).toString('hex'),
            info: "Authentication Successful",
            txn: `txn:${Date.now()}`
        });
    }

    return res.json({ status: "n", error: "UID not found" });
});

app.listen(PORT, () => {
    console.log(`Identity Service running on port ${PORT}`);
});
