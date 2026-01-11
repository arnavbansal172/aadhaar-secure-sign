import { SignJWT } from 'jose';

export interface AadhaarProfile {
    uid: string; // Last 4 digits for simplicity
    name: string;
    dob: string; // YYYY-MM-DD
    gender: 'M' | 'F' | 'O';
    address: string;
    photoUrl: string;

    // Official Govt Data (linked via e-KYC)
    isOfficial?: boolean;
    organization?: string;
    designation?: string;
    verifiedOfficial?: boolean;
}

// Mock Database of Residents
const MOCK_DB: Record<string, AadhaarProfile> = {
    "1111": {
        uid: "XXXX-XXXX-1111",
        name: "Ramesh Gupta",
        dob: "1985-05-12",
        gender: "M",
        address: "12, MG Road, Bangalore, Karnataka",
        photoUrl: "https://api.dicebear.com/7.x/avataaars/svg?seed=Ramesh",
    },
    "9999": {
        uid: "XXXX-XXXX-9999",
        name: "Hon. Justice A.K. Sikri",
        dob: "1960-03-07",
        gender: "M",
        address: "Supreme Court Judges Colony, New Delhi",
        photoUrl: "https://api.dicebear.com/7.x/avataaars/svg?seed=Justice",
        isOfficial: true,
        organization: "Supreme Court of India",
        designation: "Judge",
        verifiedOfficial: true
    },
    "5555": {
        uid: "XXXX-XXXX-5555",
        name: "Inspector Vikram Singh",
        dob: "1978-11-20",
        gender: "M",
        address: "Police Lines, Mumbai, Maharashtra",
        photoUrl: "https://api.dicebear.com/7.x/avataaars/svg?seed=Vikram",
        isOfficial: true,
        organization: "Mumbai Police",
        designation: "Inspector",
        verifiedOfficial: true
    }
};

// Secret key for internal token signing (simulating UIDAI signature)
const JWT_SECRET = new TextEncoder().encode('mock-uidai-secret-key-do-not-use-in-production');

export async function sendAadhaarOTP(uid: string): Promise<boolean> {
    // Simulate network delay
    await new Promise(resolve => setTimeout(resolve, 1000));

    // In a real app, this would trigger an SMS
    return !!MOCK_DB[uid];
}

export async function verifyAadhaarOTP(uid: string, otp: string): Promise<{ success: boolean; profile?: AadhaarProfile; token?: string }> {
    await new Promise(resolve => setTimeout(resolve, 1500));

    const profile = MOCK_DB[uid];

    // Mock Logic: OTP must be '123456' and user must exist
    if (profile && otp === '123456') {
        // Generate a signed token asserting this identity
        const token = await new SignJWT({ ...profile })
            .setProtectedHeader({ alg: 'HS256' })
            .setIssuedAt()
            .setExpirationTime('1h')
            .sign(JWT_SECRET);

        return { success: true, profile, token };
    }

    return { success: false };
}
