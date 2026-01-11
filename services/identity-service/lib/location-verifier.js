const fs = require('fs');
const path = require('path');

// Simple CSV Parser since we don't want to add heavy dependencies for the prototype
function parseCSV(filePath) {
    const content = fs.readFileSync(filePath, 'utf-8');
    const lines = content.split('\n');
    const headers = lines[0].split(',');

    // Mappings: Pincode -> { State, District }
    const locationMap = new Map();

    // Start from line 1 (skip headers)
    for (let i = 1; i < lines.length; i++) {
        const line = lines[i].trim();
        if (!line) continue;

        // Simple CSV split (assuming no commas in fields for this specific dataset)
        // Header: date,state,district,pincode,...
        const cols = line.split(',');

        // Safety check
        if (cols.length < 4) continue;

        const state = cols[1];
        const district = cols[2];
        const pincode = cols[3];

        if (pincode && !locationMap.has(pincode)) {
            locationMap.set(pincode, { state, district });
        }
    }
    return locationMap;
}

class LocationVerifier {
    constructor() {
        this.pincodeMap = new Map();
        this.isLoaded = false;
    }

    loadData(datasetPath) {
        try {
            console.log(`Loading Geo-Data from: ${datasetPath}`);
            if (fs.existsSync(datasetPath)) {
                this.pincodeMap = parseCSV(datasetPath);
                this.isLoaded = true;
                console.log(`✅ Loaded ${this.pincodeMap.size} unique pincodes.`);
            } else {
                console.warn(`⚠️ Dataset not found at ${datasetPath}. Running in bypass mode.`);
            }
        } catch (e) {
            console.error("Failed to load dataset:", e);
        }
    }

    verify(pincode, state, district) {
        if (!this.isLoaded) return { valid: true, note: "Data not loaded (Bypass)" };

        const stored = this.pincodeMap.get(pincode.toString());
        if (!stored) {
            return { valid: false, error: "Pincode not found in Government Database" };
        }

        // Fuzzy match for State/District (case-insensitive)
        const stateMatch = stored.state.toLowerCase() === state.toLowerCase();
        const districtMatch = stored.district.toLowerCase() === district.toLowerCase();

        if (stateMatch && districtMatch) {
            return { valid: true };
        }

        return {
            valid: false,
            error: `Mismatch: Pincode ${pincode} belongs to ${stored.district}, ${stored.state}`
        };
    }
}

module.exports = new LocationVerifier();
