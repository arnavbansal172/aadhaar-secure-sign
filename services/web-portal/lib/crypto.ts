// Upgrade to SHA-384 for Advanced Security
const HASH_ALGO = "SHA-384";
const SIGN_ALGO = { name: "ECDSA", namedCurve: "P-384" }; // Using P-384 curve for SHA-384

export async function generateKeyPair() {
    return await window.crypto.subtle.generateKey(
        SIGN_ALGO,
        true,
        ["sign", "verify"]
    );
}

export async function hashDocument(file: File): Promise<ArrayBuffer> {
    const buffer = await file.arrayBuffer();
    return await window.crypto.subtle.digest(HASH_ALGO, buffer);
}

// Helper to hash string metadata (for chaining)
export async function hashString(data: string): Promise<string> {
    const encoder = new TextEncoder();
    const dataBuffer = encoder.encode(data);
    const hashBuffer = await window.crypto.subtle.digest(HASH_ALGO, dataBuffer);
    return arrayBufferToBase64(hashBuffer);
}

export async function signHash(privateKey: CryptoKey, hash: ArrayBuffer): Promise<ArrayBuffer> {
    return await window.crypto.subtle.sign(
        {
            name: "ECDSA",
            hash: { name: HASH_ALGO },
        },
        privateKey,
        hash
    );
}

export async function verifySignature(publicKey: CryptoKey, signature: ArrayBuffer, hash: ArrayBuffer): Promise<boolean> {
    return await window.crypto.subtle.verify(
        {
            name: "ECDSA",
            hash: { name: HASH_ALGO },
        },
        publicKey,
        signature,
        hash
    );
}

export function arrayBufferToBase64(buffer: ArrayBuffer): string {
    let binary = "";
    const bytes = new Uint8Array(buffer);
    for (let i = 0; i < bytes.byteLength; i++) {
        binary += String.fromCharCode(bytes[i]);
    }
    return window.btoa(binary);
}

export async function importPublicKey(jwk: JsonWebKey): Promise<CryptoKey> {
    return await window.crypto.subtle.importKey(
        "jwk",
        jwk,
        SIGN_ALGO,
        true,
        ["verify"]
    );
}

// --- Redaction Logic ---

interface RedactionMeta {
    originalHash: string;
    redactedBy: string; // UID
    timestamp: string;
    reason: string;
}

/**
 * Creates a linkage for a redacted document.
 * In a real scenario, this would potentially manipulate the PDF structure.
 * Here, we create a cryptographic binding between the Old Hash and New Hash.
 */
export async function createRedactedVersion(
    originalHash: string,
    newFile: File,
    redactorUid: string,
    reason: string
) {
    const newHashBuffer = await hashDocument(newFile);
    const newHash = arrayBufferToBase64(newHashBuffer);

    const meta: RedactionMeta = {
        originalHash,
        redactedBy: redactorUid,
        timestamp: new Date().toISOString(),
        reason
    };

    // Hash the linkage metadata to sign it
    const linkageString = JSON.stringify(meta);
    const linkageHash = await hashString(linkageString);

    return {
        newHash,
        newHashBuffer,
        meta,
        linkageHash // This is what the user signs to approve the redaction
    };
}
