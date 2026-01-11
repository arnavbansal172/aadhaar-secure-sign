"use client";

import { useState } from "react";
import { Navbar } from "@/components/Navbar";
import { cn } from "@/lib/utils";
import { Loader2, Upload, CheckCircle2, XCircle, ShieldCheck, FileKey } from "lucide-react";
import { hashDocument, verifySignature, importPublicKey, arrayBufferToBase64 } from "@/lib/crypto";
import { AadhaarProfile } from "@/lib/aadhaar-mock";

interface SignatureBundle {
    meta: string;
    timestamp: string;
    signer: AadhaarProfile;
    documentHash: string;
    signature: string;
    publicKey: JsonWebKey;
}

export default function VerifyPage() {
    const [docFile, setDocFile] = useState<File | null>(null);
    const [sigFile, setSigFile] = useState<File | null>(null);
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState<'valid' | 'invalid' | null>(null);
    const [signer, setSigner] = useState<AadhaarProfile | null>(null);
    const [timestamp, setTimestamp] = useState<string | null>(null);

    const handleVerify = async () => {
        if (!docFile || !sigFile) return;
        setLoading(true);
        setResult(null);
        setSigner(null);

        try {
            // 1. Read Signature JSON
            const sigText = await sigFile.text();
            const bundle: SignatureBundle = JSON.parse(sigText);

            // 2. Hash Original Document
            const docHash = await hashDocument(docFile);
            const docHashBase64 = arrayBufferToBase64(docHash);

            // 3. Verify Document Hash matches the one signed
            if (docHashBase64 !== bundle.documentHash) {
                console.error("Document hash mismatch");
                setResult('invalid');
                setLoading(false);
                return;
            }

            // 4. Import Public Key
            const publicKey = await importPublicKey(bundle.publicKey);

            // 5. Verify Signature
            const signatureBuffer = Uint8Array.from(atob(bundle.signature), c => c.charCodeAt(0));

            // FIX: Pass signatureBuffer.buffer (ArrayBuffer) instead of the view
            const isValid = await verifySignature(publicKey, signatureBuffer.buffer, docHash);

            if (isValid) {
                setResult('valid');
                setSigner(bundle.signer);
                setTimestamp(bundle.timestamp);
            } else {
                setResult('invalid');
            }

        } catch (err) {
            console.error(err);
            setResult('invalid');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-slate-50">
            <Navbar />
            <div className="container mx-auto px-4 py-12">
                <div className="max-w-4xl mx-auto">
                    <h2 className="text-3xl font-bold text-slate-900 mb-8 flex items-center justify-center">
                        <ShieldCheck className="mr-3 text-[var(--gov-blue)]" />
                        Verify Document Authenticity
                    </h2>

                    <div className="grid md:grid-cols-2 gap-8 mb-12">
                        {/* Document Input */}
                        <div className="bg-white p-6 rounded-xl shadow-sm border">
                            <h3 className="font-semibold text-lg mb-4 flex items-center">
                                <span className="bg-slate-100 p-2 rounded-full mr-3 text-slate-600">1</span>
                                Upload Original Document
                            </h3>
                            <div className="border-2 border-dashed border-slate-300 rounded-lg p-6 text-center hover:bg-slate-50 transition-colors">
                                <input type="file" onChange={(e) => setDocFile(e.target.files?.[0] || null)} className="hidden" id="doc-upload" />
                                <label htmlFor="doc-upload" className="cursor-pointer flex flex-col items-center">
                                    {docFile ? (
                                        <div className="flex items-center text-[var(--gov-blue)] font-medium">
                                            <CheckCircle2 className="mr-2 h-5 w-5" /> {docFile.name}
                                        </div>
                                    ) : (
                                        <>
                                            <Upload className="h-8 w-8 text-slate-400 mb-2" />
                                            <span className="text-sm text-slate-600">Select Original PDF/Doc</span>
                                        </>
                                    )}
                                </label>
                            </div>
                        </div>

                        {/* Signature Input */}
                        <div className="bg-white p-6 rounded-xl shadow-sm border">
                            <h3 className="font-semibold text-lg mb-4 flex items-center">
                                <span className="bg-slate-100 p-2 rounded-full mr-3 text-slate-600">2</span>
                                Upload Verification File (.json)
                            </h3>
                            <div className="border-2 border-dashed border-slate-300 rounded-lg p-6 text-center hover:bg-slate-50 transition-colors">
                                <input type="file" accept=".json" onChange={(e) => setSigFile(e.target.files?.[0] || null)} className="hidden" id="sig-upload" />
                                <label htmlFor="sig-upload" className="cursor-pointer flex flex-col items-center">
                                    {sigFile ? (
                                        <div className="flex items-center text-[var(--gov-saffron)] font-medium">
                                            <FileKey className="mr-2 h-5 w-5" /> {sigFile.name}
                                        </div>
                                    ) : (
                                        <>
                                            <Upload className="h-8 w-8 text-slate-400 mb-2" />
                                            <span className="text-sm text-slate-600">Select .json signature file</span>
                                        </>
                                    )}
                                </label>
                            </div>
                        </div>
                    </div>

                    <div className="text-center mb-12">
                        <button
                            onClick={handleVerify}
                            disabled={!docFile || !sigFile || loading}
                            className="bg-[var(--gov-blue)] text-white px-8 py-3 rounded-full text-lg font-semibold hover:bg-[var(--gov-blue-light)] disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg"
                        >
                            {loading ? "Verifying Cryptography..." : "Verify Authenticity Now"}
                        </button>
                    </div>

                    {/* Results Section */}
                    {result && (
                        <div className={cn(
                            "rounded-2xl border-2 p-8 text-center animate-in fade-in zoom-in duration-300",
                            result === 'valid' ? "bg-green-50 border-[var(--gov-green)]" : "bg-red-50 border-red-500"
                        )}>
                            {result === 'valid' ? (
                                <div>
                                    <div className="inline-flex items-center justify-center p-3 bg-[var(--gov-green)] text-white rounded-full mb-6">
                                        <CheckCircle2 className="h-10 w-10" />
                                    </div>
                                    <h2 className="text-3xl font-bold text-[var(--gov-green)] mb-2">Signature Verified</h2>
                                    <p className="text-slate-600 mb-8">This document is authentic and has not been tampered with.</p>

                                    {signer && (
                                        <div className="bg-white rounded-xl p-6 max-w-lg mx-auto shadow-sm border flex items-center text-left">
                                            <img src={signer.photoUrl} alt="Signer" className="w-20 h-20 rounded-full object-cover border-2 border-[var(--gov-green)] mr-6" />
                                            <div>
                                                <p className="text-xs text-slate-500 uppercase tracking-wide">Signed By</p>
                                                <h3 className="text-xl font-bold text-slate-900">{signer.name}</h3>
                                                <p className="text-slate-600">{signer.address}</p>
                                                <div className="mt-2 flex items-center space-x-2">
                                                    <span className="text-xs bg-slate-100 px-2 py-1 rounded text-slate-600">
                                                        AADHAAR: **** **** {signer.uid.split('-').pop()}
                                                    </span>
                                                    {signer.isOfficial && (
                                                        <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded font-semibold flex items-center">
                                                            <ShieldCheck className="h-3 w-3 mr-1" />
                                                            {signer.designation}
                                                        </span>
                                                    )}
                                                </div>
                                                <p className="text-xs text-slate-400 mt-2">Timestamp: {new Date(timestamp!).toLocaleString()}</p>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            ) : (
                                <div>
                                    <div className="inline-flex items-center justify-center p-3 bg-red-500 text-white rounded-full mb-6">
                                        <XCircle className="h-10 w-10" />
                                    </div>
                                    <h2 className="text-3xl font-bold text-red-600 mb-2">Verification Failed</h2>
                                    <p className="text-slate-700">
                                        Checking this signature failed. This could mean:
                                    </p>
                                    <ul className="text-slate-600 mt-4 space-y-2">
                                        <li>• The document has been modified since signing.</li>
                                        <li>• The signature file does not match this document.</li>
                                        <li>• The public key is corrupted.</li>
                                    </ul>
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
