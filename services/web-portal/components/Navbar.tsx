import Link from 'next/link';
import { ShieldCheck } from 'lucide-react';

export function Navbar() {
    return (
        <nav className="border-b bg-white/80 backdrop-blur-md sticky top-0 z-50">
            <div className="container mx-auto px-4 h-16 flex items-center justify-between">
                <Link href="/" className="flex items-center space-x-2">
                    <ShieldCheck className="h-8 w-8 text-[var(--gov-blue)]" />
                    <div>
                        <h1 className="text-xl font-bold leading-none text-[var(--gov-blue)]">
                            Aadhaar<span className="text-[var(--gov-saffron)]">Secure</span>Sign
                        </h1>
                        <p className="text-xs text-muted-foreground tracking-wider uppercase">Govt. of India Initiative (Mock)</p>
                    </div>
                </Link>

                <div className="flex items-center space-x-6 text-sm font-medium">
                    <Link href="/sign" className="hover:text-[var(--gov-blue)] transition-colors">
                        Sign Document
                    </Link>
                    <Link href="/verify" className="text-slate-200 hover:text-white transition-colors">Verify</Link>
                    <Link href="/redact" className="text-slate-200 hover:text-white transition-colors">Redact</Link>
                    <Link
                        href="/login"
                        className="bg-[var(--gov-blue)] text-white px-4 py-2 rounded-md hover:bg-[var(--gov-blue-light)] transition-colors shadow-sm"
                    >
                        Official Login
                    </Link>
                </div>
            </div>
        </nav>
    );
}
