"use client";

import { useState } from "react";
import { Navbar } from "@/components/Navbar";
import { Loader2, Upload, FileDiff, ShieldAlert, ArrowRight, Save } from "lucide-react";
import { createRedactedVersion, arrayBufferToBase64 } from "@/lib/crypto";
import { verifyAadhaarOTP, AadhaarProfile } from "@/lib/aadhaar-mock";

export default function RedactPage() {
    const [step, setStep] = useState<1 | 2 | 3>(1);
    const [signedJson, setSignedJson] = useState<any>(null);
    const [redactedFile, setRedactedFile] = useState<File | null>(null);
    const [reason, setReason] = useState("");
    const [loading, setLoading] = useState(false);
    const [newBundle, setNewBundle] = useState<string | null>(null);

    const handleJsonUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (file) {
            const text = await file.text();
            setSignedJson(JSON.parse(text));
        }
    };

    const handleProcessRedaction = async () => {
        if (!signedJson || !redactedFile || !reason) return;
        setLoading(true);

        try {
            // In a real app, we would authenticate the redactor here.
            // For prototype, we simulate "Officer Redacting"
            const redactorUid = "OFFICER-001";

            const result = await createRedactedVersion(
                signedJson.documentHash, // Link to original hash
                redactedFile,
                redactorUid,
                reason
            );

            // Create the New Redacted Bundle
            // Note: This bundle is "Pending Signature" technically, but we package it for the demo
            const bundle = {
                meta: "AadhaarSecureSign Redacted v1.0",
                type: "REDACTED_VERSION",
                timestamp: new Date().toISOString(),
                parentHash: signedJson.documentHash, // CHAIN OF CUSTODY
                documentHash: result.newHash,
                redactionMeta: result.meta,
                linkageSignature: "PENDING_OFFICER_SIGNATURE" // Placeholder
            };

            setNewBundle(JSON.stringify(bundle, null, 2));
            setStep(3);
        } catch (e) {
            console.error(e);
            alert("Redaction processing failed");
        } finally {
            setLoading(false);
        }
    };

    const downloadRedactedBundle = () => {
        if (!newBundle) return;
        const blob = new Blob([newBundle], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "redacted_document.json";
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
    };

    return (
        <div className="min-h-screen bg-slate-50">
            <Navbar />
            <div className="container mx-auto px-4 py-12">
                <div className="max-w-3xl mx-auto bg-white rounded-2xl shadow-xl border overflow-hidden">
                    <div className="bg-slate-900 px-8 py-6 text-white border-b border-slate-700">
                        <h2 className="text-2xl font-bold flex items-center">
                            <FileDiff className="mr-3 text-yellow-500" />
                            Secure Document Redaction
                        </h2>
                        <p className="text-slate-400 mt-1">Create a cryptographically linked redacted version.</p>
                    </div>

                    <div className="p-8">
                        {step === 1 && (
                            <div className="space-y-6">
                                <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg text-yellow-800 flex items-start">
                                    <ShieldAlert className="h-5 w-5 mr-2 flex-shrink-0 mt-0.5" />
                                    <p className="text-sm">
                                        <strong>Protocol:</strong> Redaction creates a new document version. The original signature will be invalidated for this new file, but the <em>Chain of Custody</em> will be preserved linked to the Original Hash.
                                    </p>
                                </div>

                                <div>
                                    <label className="block font-medium text-slate-700 mb-2">1. Upload Original Signed JSON</label>
                                    <input type="file" accept=".json" onChange={handleJsonUpload} className="block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100" />
                                </div>

                                {signedJson && (
                                    <div className="bg-slate-50 p-4 rounded border">
                                        <p className="text-sm text-slate-600"><strong>Original Hash:</strong> {signedJson.documentHash.substring(0, 32)}...</p>
                                        <p className="text-sm text-slate-600"><strong>Signed By:</strong> {signedJson.signer?.name}</p>
                                    </div>
                                )}

                                <div className="pt-4">
                                    <button
                                        disabled={!signedJson}
                                        onClick={() => setStep(2)}
                                        className="w-full bg-slate-900 text-white py-3 rounded-lg disabled:opacity-50 hover:bg-slate-800 transition"
                                    >
                                        Next Step
                                    </button>
                                </div>
                            </div>
                        )}

                        {step === 2 && (
                            <div className="space-y-6">
                                <div>
                                    <label className="block font-medium text-slate-700 mb-2">2. Upload Modified (Redacted) File</label>
                                    <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center hover:bg-slate-50 transition-colors">
                                        <input type="file" onChange={(e) => setRedactedFile(e.target.files?.[0] || null)} className="hidden" id="redact-upload" />
                                        <label htmlFor="redact-upload" className="cursor-pointer flex flex-col items-center">
                                            <Upload className="h-12 w-12 text-slate-400 mb-4" />
                                            <span className="text-lg font-medium text-slate-700">
                                                {redactedFile ? redactedFile.name : "Upload the Edited File"}
                                            </span>
                                        </label>
                                    </div>
                                </div>

                                <div>
                                    <label className="block font-medium text-slate-700 mb-2">Reason for Redaction</label>
                                    <textarea
                                        value={reason}
                                        onChange={(e) => setReason(e.target.value)}
                                        className="w-full border rounded-lg p-3 focus:ring-2 ring-blue-500 outline-none"
                                        rows={3}
                                        placeholder="Ex: Removing PII for public release (Court Order 123)"
                                    />
                                </div>

                                <button
                                    onClick={handleProcessRedaction}
                                    disabled={loading || !redactedFile || !reason}
                                    className="w-full bg-yellow-600 text-white py-3 rounded-lg hover:bg-yellow-700 transition flex justify-center items-center"
                                >
                                    {loading ? <Loader2 className="animate-spin" /> : (
                                        <>
                                            <FileDiff className="mr-2 h-5 w-5" />
                                            Cryptographically Link & Generate Bundle
                                        </>
                                    )}
                                </button>
                            </div>
                        )}

                        {step === 3 && (
                            <div className="text-center py-8">
                                <div className="w-20 h-20 bg-green-100 text-green-600 rounded-full flex items-center justify-center mx-auto mb-6">
                                    <Save className="h-10 w-10" />
                                </div>
                                <h3 className="text-2xl font-bold text-slate-900 mb-2">Redacted Bundle Created</h3>
                                <p className="text-slate-600 mb-6 max-w-md mx-auto">
                                    This new bundle contains the Redacted File Hash linked to the Original Document Hash. It is ready for the officer to sign.
                                </p>

                                <button
                                    onClick={downloadRedactedBundle}
                                    className="bg-slate-900 text-white px-8 py-3 rounded-full hover:bg-slate-800 transition shadow-lg flex items-center mx-auto"
                                >
                                    Download Linked Bundle (.json)
                                </button>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
