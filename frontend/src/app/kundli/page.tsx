"use client";

import { useState } from "react";
import { generateKundli, type KundliResponse } from "@/lib/api";

export default function KundliPage() {
  const [form, setForm] = useState({
    name: "",
    date: "",
    time: "",
    latitude: "",
    longitude: "",
    timezone_offset: "5.5",
  });
  const [result, setResult] = useState<KundliResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const data = await generateKundli({
        date: form.date,
        time: form.time,
        latitude: parseFloat(form.latitude),
        longitude: parseFloat(form.longitude),
        timezone_offset: parseFloat(form.timezone_offset),
        name: form.name || undefined,
      });
      setResult(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to generate Kundli");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-12">
      <h1 className="font-heading text-4xl font-bold text-center mb-2">
        Kundli <span className="text-purple-soft">Generator</span>
      </h1>
      <p className="text-center text-gray-600 mb-10">
        Generate your complete Vedic birth chart with Swiss Ephemeris precision.
      </p>

      {/* Birth Data Form */}
      <form onSubmit={handleSubmit} className="card max-w-xl mx-auto mb-12">
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Name (optional)</label>
            <input type="text" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="w-full border rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-soft focus:border-transparent" placeholder="Your name" />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium mb-1">Birth Date *</label>
              <input type="date" required value={form.date} onChange={(e) => setForm({ ...form, date: e.target.value })}
                className="w-full border rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-soft" />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Birth Time *</label>
              <input type="time" required value={form.time} onChange={(e) => setForm({ ...form, time: e.target.value })}
                className="w-full border rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-soft" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium mb-1">Latitude *</label>
              <input type="number" step="any" required value={form.latitude} onChange={(e) => setForm({ ...form, latitude: e.target.value })}
                className="w-full border rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-soft" placeholder="e.g. 28.6139" />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Longitude *</label>
              <input type="number" step="any" required value={form.longitude} onChange={(e) => setForm({ ...form, longitude: e.target.value })}
                className="w-full border rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-soft" placeholder="e.g. 77.2090" />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Timezone (hours from UTC)</label>
            <input type="number" step="0.5" value={form.timezone_offset} onChange={(e) => setForm({ ...form, timezone_offset: e.target.value })}
              className="w-full border rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-soft" />
          </div>
          {error && <p className="text-red-500 text-sm">{error}</p>}
          <button type="submit" disabled={loading}
            className="w-full bg-gold-warm text-indigo-sacred font-bold py-3 rounded-full hover:bg-yellow-400 transition-all disabled:opacity-50">
            {loading ? "Calculating..." : "Generate Kundli"}
          </button>
        </div>
      </form>

      {/* Results */}
      {result && (
        <div className="space-y-8 animate-fade-in">
          {/* Summary Cards */}
          <div className="grid md:grid-cols-4 gap-4">
            <div className="card-sacred text-center">
              <p className="text-xs text-gray-500 uppercase tracking-wide">Lagna</p>
              <p className="font-heading text-xl font-bold text-purple-soft">{result.lagna_sign}</p>
              <p className="text-xs text-gray-500">{result.lagna_nakshatra}</p>
            </div>
            <div className="card-sacred text-center">
              <p className="text-xs text-gray-500 uppercase tracking-wide">Moon Sign</p>
              <p className="font-heading text-xl font-bold text-purple-soft">{result.moon_sign}</p>
            </div>
            <div className="card-sacred text-center">
              <p className="text-xs text-gray-500 uppercase tracking-wide">Sun Sign</p>
              <p className="font-heading text-xl font-bold text-purple-soft">{result.sun_sign}</p>
            </div>
            <div className="card-sacred text-center">
              <p className="text-xs text-gray-500 uppercase tracking-wide">Dominant Planet</p>
              <p className="font-heading text-xl font-bold text-purple-soft">{result.dominant_planet}</p>
            </div>
          </div>

          {/* Planetary Positions */}
          <div className="card">
            <h2 className="font-heading text-2xl font-bold mb-4">Planetary Positions</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left text-gray-500">
                    <th className="py-2 pr-4">Planet</th>
                    <th className="py-2 pr-4">Sign</th>
                    <th className="py-2 pr-4">Degree</th>
                    <th className="py-2 pr-4">Nakshatra</th>
                    <th className="py-2 pr-4">Pada</th>
                    <th className="py-2 pr-4">Navamsa</th>
                    <th className="py-2">Retro</th>
                  </tr>
                </thead>
                <tbody>
                  {result.planets.map((p) => (
                    <tr key={p.name} className="border-b border-gray-50">
                      <td className="py-2 pr-4 font-medium">{p.name}</td>
                      <td className="py-2 pr-4">{p.sign} <span className="text-gray-400">({p.sign_english})</span></td>
                      <td className="py-2 pr-4">{p.degree_in_sign.toFixed(2)}°</td>
                      <td className="py-2 pr-4">{p.nakshatra}</td>
                      <td className="py-2 pr-4">{p.pada}</td>
                      <td className="py-2 pr-4">{p.navamsa_sign}</td>
                      <td className="py-2">{p.is_retrograde ? "℞" : "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Houses */}
          <div className="card">
            <h2 className="font-heading text-2xl font-bold mb-4">Houses (Bhavas)</h2>
            <div className="grid grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-3">
              {result.houses.map((h) => (
                <div key={h.number} className="card-sacred text-center text-sm">
                  <p className="font-bold text-purple-soft">House {h.number}</p>
                  <p className="text-xs text-gray-600">{h.sign}</p>
                  {h.planets.length > 0 && (
                    <p className="text-xs mt-1 text-gold-warm font-medium">{h.planets.join(", ")}</p>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Dasha */}
          <div className="card">
            <h2 className="font-heading text-2xl font-bold mb-4">Vimshottari Mahadasha</h2>
            <div className="space-y-2">
              {result.mahadasha.map((md) => {
                const now = new Date();
                const start = new Date(md.start_date);
                const end = new Date(md.end_date);
                const isCurrent = now >= start && now <= end;
                return (
                  <div key={md.lord + md.start_date} className={`flex items-center justify-between p-3 rounded-lg ${isCurrent ? "bg-purple-soft/10 border border-purple-soft/30" : "bg-gray-50"}`}>
                    <div>
                      <span className="font-bold">{md.lord}</span>
                      {isCurrent && <span className="ml-2 text-xs bg-purple-soft text-white px-2 py-0.5 rounded-full">Current</span>}
                    </div>
                    <div className="text-sm text-gray-500">
                      {start.toLocaleDateString()} — {end.toLocaleDateString()} ({md.years.toFixed(1)}y)
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* AI Interpretation */}
          {result.interpretation && (
            <div className="card-sacred">
              <h2 className="font-heading text-2xl font-bold mb-4">AI Interpretation</h2>
              <p className="text-gray-700 leading-relaxed whitespace-pre-line">{result.interpretation}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
