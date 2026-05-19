"use client";

import { useState, useEffect } from "react";
import { getAllHoroscopes, type HoroscopeResponse } from "@/lib/api";

const SIGNS = [
  { name: "Mesha", english: "Aries", icon: "♈" },
  { name: "Vrishabha", english: "Taurus", icon: "♉" },
  { name: "Mithuna", english: "Gemini", icon: "♊" },
  { name: "Karka", english: "Cancer", icon: "♋" },
  { name: "Simha", english: "Leo", icon: "♌" },
  { name: "Kanya", english: "Virgo", icon: "♍" },
  { name: "Tula", english: "Libra", icon: "♎" },
  { name: "Vrishchika", english: "Scorpio", icon: "♏" },
  { name: "Dhanu", english: "Sagittarius", icon: "♐" },
  { name: "Makara", english: "Capricorn", icon: "♑" },
  { name: "Kumbha", english: "Aquarius", icon: "♒" },
  { name: "Meena", english: "Pisces", icon: "♓" },
];

export default function HoroscopePage() {
  const [horoscopes, setHoroscopes] = useState<HoroscopeResponse[]>([]);
  const [selected, setSelected] = useState<HoroscopeResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getAllHoroscopes()
      .then((data) => {
        setHoroscopes(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : "Failed to load horoscopes");
        setLoading(false);
      });
  }, []);

  return (
    <div className="max-w-6xl mx-auto px-4 py-12">
      <h1 className="font-heading text-4xl font-bold text-center mb-2">
        Daily <span className="text-purple-soft">Horoscope</span>
      </h1>
      <p className="text-center text-gray-600 mb-10">
        AI-generated Vedic predictions based on today&apos;s Panchang and planetary transits.
      </p>

      {loading && (
        <div className="text-center py-20">
          <div className="inline-block w-8 h-8 border-4 border-purple-soft/30 border-t-purple-soft rounded-full animate-spin" />
          <p className="mt-4 text-gray-500">Loading today&apos;s predictions...</p>
        </div>
      )}

      {error && <p className="text-center text-red-500 py-10">{error}</p>}

      {!loading && !error && !selected && (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          {SIGNS.map((sign, idx) => {
            const h = horoscopes.find((ho) => ho.sign_english === sign.english);
            return (
              <button
                key={sign.english}
                onClick={() => h && setSelected(h)}
                className="card-sacred text-center hover:shadow-lg transition-all hover:-translate-y-1 cursor-pointer"
              >
                <span className="text-4xl block mb-2">{sign.icon}</span>
                <p className="font-heading text-lg font-bold">{sign.name}</p>
                <p className="text-xs text-gray-500">{sign.english}</p>
                {h?.mood && (
                  <p className="text-xs mt-2 text-purple-soft font-medium">{h.mood}</p>
                )}
              </button>
            );
          })}
        </div>
      )}

      {selected && (
        <div className="max-w-2xl mx-auto animate-fade-in">
          <button
            onClick={() => setSelected(null)}
            className="text-purple-soft text-sm mb-6 hover:underline"
          >
            ← Back to all signs
          </button>
          <div className="card-sacred">
            <div className="text-center mb-6">
              <span className="text-5xl block mb-2">
                {SIGNS.find((s) => s.english === selected.sign_english)?.icon}
              </span>
              <h2 className="font-heading text-2xl font-bold">
                {selected.sign} ({selected.sign_english})
              </h2>
              <p className="text-sm text-gray-500">{selected.date}</p>
            </div>
            <p className="text-gray-700 leading-relaxed whitespace-pre-line mb-6">
              {selected.prediction}
            </p>
            <div className="flex justify-center gap-6 text-sm">
              {selected.lucky_number !== null && (
                <div className="text-center">
                  <p className="text-gray-500">Lucky Number</p>
                  <p className="font-bold text-purple-soft text-lg">{selected.lucky_number}</p>
                </div>
              )}
              {selected.lucky_color && (
                <div className="text-center">
                  <p className="text-gray-500">Lucky Color</p>
                  <p className="font-bold text-purple-soft text-lg">{selected.lucky_color}</p>
                </div>
              )}
              {selected.mood && (
                <div className="text-center">
                  <p className="text-gray-500">Mood</p>
                  <p className="font-bold text-purple-soft text-lg">{selected.mood}</p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
