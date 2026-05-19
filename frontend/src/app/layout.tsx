import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "JyotishAI — Free AI-Powered Vedic Astrology",
  description:
    "India's first 100% free AI-powered Vedic astrology platform. Get your Kundli, daily horoscope, Panchang, compatibility matching, and chat with an AI astrologer.",
  keywords: [
    "vedic astrology", "kundli", "horoscope", "panchang", "jyotish",
    "birth chart", "kundli milan", "rashifal", "nakshatra",
  ],
  openGraph: {
    title: "JyotishAI — Free AI-Powered Vedic Astrology",
    description: "India's first 100% free AI-powered Vedic astrology platform.",
    type: "website",
    locale: "en_IN",
  },
};

function Navbar() {
  return (
    <nav className="bg-indigo-sacred text-white sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
        <a href="/" className="flex items-center gap-2">
          <span className="text-2xl">✦</span>
          <span className="font-heading text-xl font-bold text-gold-warm">JyotishAI</span>
        </a>
        <div className="hidden md:flex items-center gap-6 text-sm font-medium">
          <a href="/kundli" className="hover:text-gold-warm transition-colors">Kundli</a>
          <a href="/horoscope" className="hover:text-gold-warm transition-colors">Horoscope</a>
          <a href="/panchang" className="hover:text-gold-warm transition-colors">Panchang</a>
          <a href="/compatibility" className="hover:text-gold-warm transition-colors">Compatibility</a>
          <a href="/chat" className="bg-gold-warm text-indigo-sacred px-4 py-2 rounded-full font-semibold hover:bg-yellow-500 transition-colors">
            Ask AI Astrologer
          </a>
        </div>
      </div>
    </nav>
  );
}

function Footer() {
  return (
    <footer className="bg-indigo-sacred text-white/70 py-12 mt-16">
      <div className="max-w-7xl mx-auto px-4 text-center">
        <p className="font-heading text-xl text-gold-warm mb-2">JyotishAI</p>
        <p className="text-sm mb-6">India&apos;s first 100% free AI-powered Vedic astrology platform</p>
        <div className="flex justify-center gap-6 text-sm mb-6">
          <a href="/kundli" className="hover:text-white transition-colors">Kundli</a>
          <a href="/horoscope" className="hover:text-white transition-colors">Horoscope</a>
          <a href="/panchang" className="hover:text-white transition-colors">Panchang</a>
          <a href="/compatibility" className="hover:text-white transition-colors">Compatibility</a>
          <a href="/chat" className="hover:text-white transition-colors">AI Chat</a>
        </div>
        <p className="text-xs text-white/40">
          Powered by Swiss Ephemeris &amp; Claude AI. Calculations use Lahiri ayanamsa &amp; Whole Sign houses.
        </p>
        <p className="text-xs text-white/40 mt-1">&copy; 2026 JyotishAI. All rights reserved.</p>
      </div>
    </footer>
  );
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col">
        <Navbar />
        <main className="flex-1">{children}</main>
        <Footer />
      </body>
    </html>
  );
}
