/**
 * Enterprise Security Utility
 * Implements AES-256-GCM for Data-at-Rest Protection.
 * 
 * Note: In a real backend, this would usually run on the server side
 * before saving to DB/S3. Here we simulate it on the client for demonstration.
 */

// Generate a random Data Encryption Key (DEK)
export async function generateDEK(): Promise<CryptoKey> {
    return await window.crypto.subtle.generateKey(
        {
            name: "AES-GCM",
            length: 256,
        },
        true,
        ["encrypt", "decrypt"]
    );
}

// Encrypt any string data (e.g., PII metadata) using AES-256
export async function encryptData(key: CryptoKey, plaintext: string) {
    const encoder = new TextEncoder();
    const data = encoder.encode(plaintext);

    // 96-bit IV (Initialization Vector) recommended for GCM
    const iv = window.crypto.getRandomValues(new Uint8Array(12));

    const encryptedContent = await window.crypto.subtle.encrypt(
        {
            name: "AES-GCM",
            iv: iv,
        },
        key,
        data as unknown as BufferSource
    );

    return {
        ciphertext: arrayBufferToBase64(encryptedContent),
        iv: arrayBufferToBase64(iv.buffer)
    };
}

// Decrypt data
export async function decryptData(key: CryptoKey, ciphertext: string, iv: string) {
    const decoder = new TextDecoder();

    const encryptedData = base64ToArrayBuffer(ciphertext);
    const ivBuffer = base64ToArrayBuffer(iv);

    const decryptedContent = await window.crypto.subtle.decrypt(
        {
            name: "AES-GCM",
            iv: ivBuffer,
        } as AesGcmParams,
        key,
        encryptedData as unknown as BufferSource
    );

    return decoder.decode(decryptedContent);
}

// --- Helpers ---

function arrayBufferToBase64(buffer: ArrayBuffer): string {
    let binary = "";
    const bytes = new Uint8Array(buffer);
    for (let i = 0; i < bytes.byteLength; i++) {
        binary += String.fromCharCode(bytes[i]);
    }
    return window.btoa(binary);
}

function base64ToArrayBuffer(base64: string): Uint8Array {
    const binaryString = window.atob(base64);
    const len = binaryString.length;
    const bytes = new Uint8Array(len);
    for (let i = 0; i < len; i++) {
        bytes[i] = binaryString.charCodeAt(i);
    }
    return bytes;
}
