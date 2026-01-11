import Link from "next/link";
import { Navbar } from "@/components/Navbar";
import { Shield, FileSignature, CheckCircle2, Lock } from "lucide-react";

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-50">
      <Navbar />

      {/* Hero Section */}
      <section className="relative overflow-hidden pt-20 pb-32">
        <div className="container mx-auto px-4 text-center z-10 relative">
          <div className="inline-flex items-center rounded-full border px-3 py-1 text-sm leading-6 text-[var(--gov-blue)] ring-1 ring-gray-900/10 mb-8 bg-white shadow-sm">
            <span className="font-semibold text-[var(--gov-saffron)] px-2">New</span> Secure e-Signing for Digital India
          </div>

          <h1 className="mx-auto max-w-4xl text-5xl font-bold tracking-tight text-slate-900 sm:text-7xl mb-6">
            Authenticated Signatures via <span className="text-[var(--gov-blue)]">Aadhaar</span>
          </h1>

          <p className="mx-auto max-w-2xl text-lg leading-8 text-slate-600 mb-10">
            A next-generation digital signing platform linked directly to biometric identity.
            Verifiable, Immutable, and Legally Compliant for Government and Private sectors.
          </p>

          <div className="flex items-center justify-center gap-x-6">
            <Link
              href="/sign"
              className="rounded-md bg-[var(--gov-blue)] px-8 py-3.5 text-sm font-semibold text-white shadow-sm hover:bg-[var(--gov-blue-light)] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600 transition-all flex items-center"
            >
              <FileSignature className="mr-2 h-5 w-5" />
              Sign a Document
            </Link>
            <Link
              href="/verify"
              className="rounded-md bg-white px-8 py-3.5 text-sm font-semibold text-[var(--gov-blue)] shadow-sm ring-1 ring-inset ring-slate-300 hover:bg-slate-50 transition-all flex items-center"
            >
              <CheckCircle2 className="mr-2 h-5 w-5" />
              Verify Signature
            </Link>
          </div>
        </div>

        {/* Background Pattern */}
        <div className="absolute inset-0 -z-10 h-full w-full bg-white [background:radial-gradient(#e5e7eb_1px,transparent_1px)] [background-size:16px_16px] [mask-image:radial-gradient(ellipse_50%_50%_at_50%_50%,#000_70%,transparent_100%)]"></div>
      </section>

      {/* Features Grid */}
      <section className="py-24 bg-white">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-3 gap-12">
            <FeatureCard
              icon={<Shield className="h-10 w-10 text-[var(--gov-green)]" />}
              title="Identity Linked"
              description="Every signature is cryptographically linked to a verified Aadhaar identity using secure biometric authentication simulations."
            />
            <FeatureCard
              icon={<Lock className="h-10 w-10 text-[var(--gov-blue)]" />}
              title="Tamper Proof"
              description="Documents are hashed and signed. Any modification to the document invalidates the signature instantly."
            />
            <FeatureCard
              icon={<CheckCircle2 className="h-10 w-10 text-[var(--gov-saffron)]" />}
              title="Instant Verification"
              description="Publicly verify the authenticity of any signed document. Confirm the signer's identity and official status."
            />
          </div>
        </div>
      </section>

      {/* Trust Footer */}
      <footer className="bg-slate-900 py-12 text-slate-400 text-sm">
        <div className="container mx-auto px-4 text-center">
          <p>&copy; 2024 AadhaarSecureSign. A Prototype for Digital Governance.</p>
        </div>
      </footer>
    </main>
  );
}

function FeatureCard({ icon, title, description }: { icon: React.ReactNode, title: string, description: string }) {
  return (
    <div className="flex flex-col items-center text-center p-6 rounded-2xl bg-slate-50 border border-slate-100 hover:shadow-lg transition-shadow">
      <div className="mb-4 p-3 bg-white rounded-full shadow-sm">
        {icon}
      </div>
      <h3 className="text-xl font-bold text-slate-900 mb-2">{title}</h3>
      <p className="text-slate-600">{description}</p>
    </div>
  );
}
