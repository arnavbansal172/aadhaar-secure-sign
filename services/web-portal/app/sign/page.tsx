"use client";

import { useState } from "react";
import { Navbar } from "@/components/Navbar";
import { cn } from "@/lib/utils";
import { Loader2, Upload, Fingerprint, FileCheck, ShieldCheck, Download, CheckCircle2, FileSignature } from "lucide-react";
import Link from 'next/link';
import { verifyAadhaarOTP, AadhaarProfile } from "@/lib/aadhaar-mock";
import { generateKeyPair, hashDocument, signHash, arrayBufferToBase64 } from "@/lib/crypto";

export default function SignPage() {
  const [step, setStep] = useState<1 | 2 | 3>(1);
  const [file, setFile] = useState<File | null>(null);
  const [uid, setUid] = useState("");
  const [otp, setOtp] = useState("");
  const [loading, setLoading] = useState(false);
  const [profile, setProfile] = useState<AadhaarProfile | null>(null);
  const [signedData, setSignedData] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await verifyAadhaarOTP(uid, otp);
      if (res.success && res.profile) {
        setProfile(res.profile);
        setStep(2);
      } else {
        alert("Authentication Failed! Use OTP 123456 and valid UID (1111, 9999, 5555)");
      }
    } finally {
      setLoading(false);
    }
  };

  const handleSign = async () => {
    if (!file || !profile) return;
    setLoading(true);
    try {
      const hash = await hashDocument(file);
      const keys = await generateKeyPair();
      const signature = await signHash(keys.privateKey, hash);
      const publicKeyJwk = await window.crypto.subtle.exportKey("jwk", keys.publicKey);

      const bundle = {
        meta: "AadhaarSecureSign v1.0",
        timestamp: new Date().toISOString(),
        signer: profile,
        documentHash: arrayBufferToBase64(hash),
        signature: arrayBufferToBase64(signature),
        publicKey: publicKeyJwk
      };

      setSignedData(JSON.stringify(bundle, null, 2));
      setStep(3);
    } catch (err) {
      console.error(err);
      alert("Signing Failed");
    } finally {
      setLoading(false);
    }
  };

  const downloadSignature = () => {
    if (!signedData) return;
    const blob = new Blob([signedData], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = (file ? file.name : "document") + ".sig.json";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <div className="container mx-auto px-4 py-12">
        <div className="max-w-3xl mx-auto bg-white rounded-2xl shadow-xl border overflow-hidden">

          <div className="bg-slate-900 px-8 py-6 text-white">
            <h2 className="text-2xl font-bold flex items-center">
              <FileCheck className="mr-3 text-[var(--gov-saffron)]" />
              Sign Document
            </h2>
            <p className="text-slate-400 mt-1">Step {step} of 3</p>
          </div>

          <div className="p-8">
            {step === 1 && (
              <div className="space-y-8">
                <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center hover:bg-slate-50 transition-colors">
                  <input type="file" onChange={handleFileChange} className="hidden" id="file-upload" />
                  <label htmlFor="file-upload" className="cursor-pointer flex flex-col items-center">
                    <Upload className="h-12 w-12 text-slate-400 mb-4" />
                    <span className="text-lg font-medium text-slate-700">
                      {file ? file.name : "Click to upload document (PDF, Docx)"}
                    </span>
                    <span className="text-sm text-slate-500 mt-2">Maximum file size 10MB</span>
                  </label>
                </div>

                {file && (
                  <form onSubmit={handleAuth} className="bg-slate-50 p-6 rounded-xl border border-slate-200">
                    <h3 className="text-lg font-semibold text-slate-800 mb-4 flex items-center">
                      <Fingerprint className="mr-2 text-[var(--gov-blue)]" />
                      Aadhaar Authentication
                    </h3>
                    <div className="grid grid-cols-2 gap-4 mb-4">
                      <div>
                        <label className="block text-sm font-medium text-slate-600 mb-1">Last 4 Digits of Aadhaar</label>
                        <input
                          type="text"
                          maxLength={4}
                          value={uid}
                          onChange={(e) => setUid(e.target.value)}
                          className="w-full px-3 py-2 border rounded-md focus:ring-2 focus:ring-[var(--gov-blue)] outline-none"
                          placeholder="XXXX"
                          required
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-slate-600 mb-1">OTP</label>
                        <input
                          type="text"
                          value={otp}
                          onChange={(e) => setOtp(e.target.value)}
                          className="w-full px-3 py-2 border rounded-md focus:ring-2 focus:ring-[var(--gov-blue)] outline-none"
                          placeholder="123456"
                          required
                        />
                        <p className="text-xs text-slate-400 mt-1">Use 123456 for testing</p>
                      </div>
                    </div>
                    <button
                      type="submit"
                      disabled={loading}
                      className="w-full bg-[var(--gov-blue)] hover:bg-[var(--gov-blue-light)] text-white py-3 rounded-md font-medium transition-colors flex justify-center"
                    >
                      {loading ? <Loader2 className="animate-spin" /> : "Verify Identity"}
                    </button>
                    <p className="text-xs text-center text-slate-400 mt-3">
                      By verifying, you agree to sign the uploaded document.
                    </p>
                  </form>
                )}
              </div>
            )}

            {step === 2 && profile && (
              <div className="text-center space-y-6">
                <div className="bg-green-50 border border-green-200 rounded-xl p-6 inline-block w-full max-w-md">
                  <div className="w-20 h-20 mx-auto rounded-full overflow-hidden border-4 border-white shadow-md mb-4 bg-white">
                    <img src={profile.photoUrl} alt="Profile" className="w-full h-full object-cover" />
                  </div>
                  <h3 className="text-xl font-bold text-slate-900">{profile.name}</h3>
                  <p className="text-slate-600">{profile.address}</p>
                  {profile.isOfficial && (
                    <div className="mt-2 inline-flex items-center px-3 py-1 rounded-full bg-[var(--gov-blue)] text-white text-xs font-medium">
                      <ShieldCheck className="h-3 w-3 mr-1" />
                      {profile.designation} - {profile.organization}
                    </div>
                  )}
                </div>

                <p className="text-slate-600 max-w-md mx-auto">
                  You are about to digitally sign <strong>{file?.name}</strong> using your derived private key. This action is irreversible.
                </p>

                <button
                  onClick={handleSign}
                  disabled={loading}
                  className="w-full max-w-md mx-auto bg-[var(--gov-green)] hover:bg-green-700 text-white py-3 rounded-md font-medium transition-colors flex justify-center items-center shadow-lg"
                >
                  {loading ? <Loader2 className="animate-spin mr-2" /> : <FileSignature className="mr-2" />}
                  Sign Document Now
                </button>
              </div>
            )}

            {step === 3 && (
              <div className="text-center py-10">
                <div className="w-24 h-24 bg-green-100 text-green-600 rounded-full flex items-center justify-center mx-auto mb-6">
                  <CheckCircle2 className="h-12 w-12" />
                </div>
                <h2 className="text-3xl font-bold text-slate-900 mb-2">Signature Applied!</h2>
                <p className="text-slate-600 mb-8">
                  Your document has been securely signed and timestamped.
                </p>

                <button
                  onClick={downloadSignature}
                  className="bg-slate-900 text-white px-8 py-3 rounded-md hover:bg-slate-800 transition-colors flex items-center mx-auto"
                >
                  <Download className="mr-2" />
                  Download Signature File (.json)
                </button>
                <div className="mt-6">
                  <Link href="/" className="text-[var(--gov-blue)] hover:underline">Return Home</Link>
                </div>
              </div>
            )}

          </div>
        </div>
      </div>
    </div>
  );
}
