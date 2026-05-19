import Link from "next/link";

const FEATURES = [
  {
    title: "Kundli Generator",
    description: "Complete Vedic birth chart with planetary positions, houses, Navamsa, and Vimshottari Dasha — powered by Swiss Ephemeris.",
    icon: "🪐",
    href: "/kundli",
    color: "from-purple-soft/20 to-indigo-sacred/10",
  },
  {
    title: "Daily Horoscope",
    description: "AI-generated Vedic predictions for all 12 rashis, based on today's Panchang and planetary transits.",
    icon: "⭐",
    href: "/horoscope",
    color: "from-gold-warm/20 to-yellow-100/30",
  },
  {
    title: "Panchang",
    description: "Today's Tithi, Nakshatra, Yoga, Karana, Rahu Kaal, sunrise and sunset for your location.",
    icon: "📅",
    href: "/panchang",
    color: "from-orange-100/40 to-red-100/20",
  },
  {
    title: "Kundli Milan",
    description: "Ashtakoot 36-point compatibility matching with Mangal Dosha check and AI-interpreted analysis.",
    icon: "💑",
    href: "/compatibility",
    color: "from-pink-100/40 to-rose-100/20",
  },
  {
    title: "AI Astrologer",
    description: "Chat with a wise AI Vedic astrologer. Ask about your chart, dashas, remedies, and life guidance.",
    icon: "🔮",
    href: "/chat",
    color: "from-indigo-sacred/10 to-purple-soft/20",
  },
];

export default function HomePage() {
  return (
    <>
      {/* Hero */}
      <section className="bg-sacred text-white py-24 px-4 text-center relative overflow-hidden">
        <div className="absolute inset-0 opacity-10" style={{
          backgroundImage: "radial-gradient(circle at 20% 50%, #C9A84C 1px, transparent 1px), radial-gradient(circle at 80% 20%, #C9A84C 1px, transparent 1px), radial-gradient(circle at 60% 80%, #C9A84C 1px, transparent 1px)",
          backgroundSize: "200px 200px, 300px 300px, 250px 250px",
        }} />
        <div className="relative max-w-4xl mx-auto">
          <p className="text-gold-warm text-sm font-semibold tracking-widest uppercase mb-4">
            India&apos;s First Free AI-Powered Platform
          </p>
          <h1 className="font-heading text-5xl md:text-6xl font-bold mb-6 leading-tight">
            Vedic Astrology,<br />
            <span className="text-gold-warm">Reimagined with AI</span>
          </h1>
          <p className="text-white/80 text-lg max-w-2xl mx-auto mb-10">
            Accurate Kundli generation using Swiss Ephemeris, AI-powered interpretations
            by Claude, daily horoscopes, Panchang, and compatibility matching — all 100% free.
          </p>
          <div className="flex flex-wrap justify-center gap-4">
            <Link
              href="/kundli"
              className="bg-gold-warm text-indigo-sacred px-8 py-3 rounded-full font-bold text-lg hover:bg-yellow-400 transition-all hover:scale-105"
            >
              Generate Your Kundli
            </Link>
            <Link
              href="/chat"
              className="border-2 border-gold-warm text-gold-warm px-8 py-3 rounded-full font-bold text-lg hover:bg-gold-warm hover:text-indigo-sacred transition-all"
            >
              Talk to AI Astrologer
            </Link>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="max-w-7xl mx-auto px-4 py-20">
        <h2 className="font-heading text-3xl font-bold text-center mb-4">
          Everything You Need for <span className="text-purple-soft">Vedic Guidance</span>
        </h2>
        <p className="text-center text-gray-600 mb-12 max-w-2xl mx-auto">
          Powered by Swiss Ephemeris for astronomical accuracy and Claude AI for insightful interpretations.
          No subscriptions, no paywalls.
        </p>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {FEATURES.map((f) => (
            <Link key={f.href} href={f.href} className="group">
              <div className={`card-sacred h-full hover:shadow-lg transition-all hover:-translate-y-1 bg-gradient-to-br ${f.color}`}>
                <span className="text-4xl mb-4 block">{f.icon}</span>
                <h3 className="font-heading text-xl font-bold mb-2 group-hover:text-purple-soft transition-colors">
                  {f.title}
                </h3>
                <p className="text-gray-600 text-sm leading-relaxed">{f.description}</p>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Trust Section */}
      <section className="bg-indigo-sacred/5 py-16 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="font-heading text-2xl font-bold mb-8">Why JyotishAI?</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div>
              <p className="text-3xl mb-2">🎯</p>
              <h3 className="font-bold mb-1">Astronomically Accurate</h3>
              <p className="text-sm text-gray-600">Swiss Ephemeris with Lahiri ayanamsa — the gold standard for Vedic calculations.</p>
            </div>
            <div>
              <p className="text-3xl mb-2">🤖</p>
              <h3 className="font-bold mb-1">AI-Powered Insights</h3>
              <p className="text-sm text-gray-600">Claude AI interprets your chart with wisdom, warmth, and Vedic authenticity.</p>
            </div>
            <div>
              <p className="text-3xl mb-2">🆓</p>
              <h3 className="font-bold mb-1">100% Free Forever</h3>
              <p className="text-sm text-gray-600">No hidden charges, no premium tiers, no paywalls. Vedic wisdom for everyone.</p>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
