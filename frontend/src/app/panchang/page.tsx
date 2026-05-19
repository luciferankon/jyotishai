"use client";

import { useState } from "react";
import { getPanchang, type PanchangResponse } from "@/lib/api";

export default function PanchangPage() {
  const today = new Date().toISOString().split("T")[0];
  const [form, setForm] = useState({
    date: today,
    latitude: "28.6139",
    longitude: "77.2090",
    timezone_offset: "5.5",
  });
  const [result, setResult] = useState<PanchangResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const data = await getPanchang({
        date: form.date,
        latitude: parseFloat(form.latitude),
        longitude: parseFloat(form.longitude),
        timezone_offset: parseFloat(form.timezone_offset),
      });
      setResult(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to fetch Panchang");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-12">
      <h1 className="font-heading text-4xl font-bold text-center mb-2">
        Daily <span className="text-purple-soft">Panchang</span>
      </h1>
      <p className="text-center text-gray-600 mb-10">
        Tithi, Nakshatra, Yoga, Karana, Rahu Kaal and more for your location.
      </p>

      <form onSubmit={handleSubmit} className="card max-w-xl mx-auto mb-12">
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Date</label>
            <input
              type="date"
              value={form.date}
              onChange={(e) => setForm({ ...form, date: e.target.value })}
              className="w-full border rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-soft"
            />
          </div>
          <div className="grid grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium mb-1">Latitude</label>
              <input
                type="number"
                step="any"
                value={form.latitude}
                onChange={(e) => setForm({ ...form, latitude: e.target.value })}
                className="w-full border rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-soft"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Longitude</label>
              <input
                type="number"
                step="any"
                value={form.longitude}
                onChange={(e) => setForm({ ...form, longitude: e.target.value })}
                className="w-full border rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-soft"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Timezone</label>
              <input
                type="number"
                step="0.5"
                value={form.timezone_offset}
                onChange={(e) => setForm({ ...form, timezone_offset: e.target.value })}
                className="w-full border rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-soft"
              />
            </div>
          </div>
          {error && <p className="text-red-500 text-sm">{error}</p>}
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-gold-warm text-indigo-sacred font-bold py-3 rounded-full hover:bg-yellow-400 transition-all disabled:opacity-50"
          >
            {loading ? "Calculating..." : "Get Panchang"}
          </button>
        </div>
      </form>

      {result && (
        <div className="animate-fade-in space-y-6">
          {/* Header */}
          <div className="card-sacred text-center">
            <p className="text-sm text-gray-500">{result.weekday}</p>
            <h2 className="font-heading text-2xl font-bold">{result.date}</h2>
            <p className="text-sm text-gray-500">Weekday Ruler: {result.weekday_ruler}</p>
          </div>

          {/* Panchang Elements */}
          <div className="grid md:grid-cols-2 gap-4">
            <div className="card-sacred">
              <h3 className="font-heading text-lg font-bold mb-3 text-purple-soft">Panchangam</h3>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-gray-500">Tithi</span>
                  <span className="font-medium">{result.tithi}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Nakshatra</span>
                  <span className="font-medium">{result.nakshatra}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Yoga</span>
                  <span className="font-medium">{result.yoga}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Karana</span>
                  <span className="font-medium">{result.karana}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Moon Sign</span>
                  <span className="font-medium">{result.moon_sign}</span>
                </div>
              </div>
            </div>

            <div className="card-sacred">
              <h3 className="font-heading text-lg font-bold mb-3 text-purple-soft">Sun &amp; Timings</h3>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-gray-500">Sunrise</span>
                  <span className="font-medium">{result.sunrise}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Sunset</span>
                  <span className="font-medium">{result.sunset}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-500">Rahu Kaal</span>
                  <span className="font-medium text-red-600">
                    {result.rahu_kaal_start} — {result.rahu_kaal_end}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
