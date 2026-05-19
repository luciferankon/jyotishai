"use client";

import { useState } from "react";
import { calculateCompatibility, type CompatibilityResponse } from "@/lib/api";

interface PersonForm {
  date: string;
  time: string;
  latitude: string;
  longitude: string;
  timezone_offset: string;
}

const emptyPerson: PersonForm = {
  date: "",
  time: "",
  latitude: "",
  longitude: "",
  timezone_offset: "5.5",
};

const KOOTA_LABELS = [
  { key: "varna", label: "Varna", max: 1 },
  { key: "vashya", label: "Vashya", max: 2 },
  { key: "tara", label: "Tara", max: 3 },
  { key: "yoni", label: "Yoni", max: 4 },
  { key: "graha_maitri", label: "Graha Maitri", max: 5 },
  { key: "gana", label: "Gana", max: 6 },
  { key: "bhakoot", label: "Bhakoot", max: 7 },
  { key: "nadi", label: "Nadi", max: 8 },
] as const;

export default function CompatibilityPage() {
  const [person1, setPerson1] = useState<PersonForm>({ ...emptyPerson });
  const [person2, setPerson2] = useState<PersonForm>({ ...emptyPerson });
  const [result, setResult] = useState<CompatibilityResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const data = await calculateCompatibility(
        {
          date: person1.date,
          time: person1.time,
          latitude: parseFloat(person1.latitude),
          longitude: parseFloat(person1.longitude),
          timezone_offset: parseFloat(person1.timezone_offset),
        },
        {
          date: person2.date,
          time: person2.time,
          latitude: parseFloat(person2.latitude),
          longitude: parseFloat(person2.longitude),
          timezone_offset: parseFloat(person2.timezone_offset),
        }
      );
      setResult(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to calculate compatibility");
    } finally {
      setLoading(false);
    }
  };

  const PersonFormFields = ({
    label,
    person,
    setPerson,
  }: {
    label: string;
    person: PersonForm;
    setPerson: (p: PersonForm) => void;
  }) => (
    <div className="card">
      <h3 className="font-heading text-lg font-bold mb-4 text-purple-soft">{label}</h3>
      <div className="space-y-3">
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-xs font-medium mb-1">Birth Date *</label>
            <input
              type="date"
              required
              value={person.date}
              onChange={(e) => setPerson({ ...person, date: e.target.value })}
              className="w-full border rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-purple-soft"
            />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Birth Time *</label>
            <input
              type="time"
              required
              value={person.time}
              onChange={(e) => setPerson({ ...person, time: e.target.value })}
              className="w-full border rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-purple-soft"
            />
          </div>
        </div>
        <div className="grid grid-cols-3 gap-3">
          <div>
            <label className="block text-xs font-medium mb-1">Latitude *</label>
            <input
              type="number"
              step="any"
              required
              value={person.latitude}
              onChange={(e) => setPerson({ ...person, latitude: e.target.value })}
              className="w-full border rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-purple-soft"
              placeholder="28.61"
            />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Longitude *</label>
            <input
              type="number"
              step="any"
              required
              value={person.longitude}
              onChange={(e) => setPerson({ ...person, longitude: e.target.value })}
              className="w-full border rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-purple-soft"
              placeholder="77.20"
            />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Timezone</label>
            <input
              type="number"
              step="0.5"
              value={person.timezone_offset}
              onChange={(e) => setPerson({ ...person, timezone_offset: e.target.value })}
              className="w-full border rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-purple-soft"
            />
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="max-w-5xl mx-auto px-4 py-12">
      <h1 className="font-heading text-4xl font-bold text-center mb-2">
        Kundli <span className="text-purple-soft">Milan</span>
      </h1>
      <p className="text-center text-gray-600 mb-10">
        Ashtakoot 36-point compatibility matching with Mangal Dosha check.
      </p>

      <form onSubmit={handleSubmit} className="space-y-6 mb-12">
        <div className="grid md:grid-cols-2 gap-6">
          <PersonFormFields label="Person 1" person={person1} setPerson={setPerson1} />
          <PersonFormFields label="Person 2" person={person2} setPerson={setPerson2} />
        </div>
        {error && <p className="text-red-500 text-sm text-center">{error}</p>}
        <div className="text-center">
          <button
            type="submit"
            disabled={loading}
            className="bg-gold-warm text-indigo-sacred font-bold px-12 py-3 rounded-full hover:bg-yellow-400 transition-all disabled:opacity-50"
          >
            {loading ? "Matching..." : "Check Compatibility"}
          </button>
        </div>
      </form>

      {result && (
        <div className="space-y-8 animate-fade-in">
          {/* Score Circle */}
          <div className="text-center">
            <div className="inline-flex items-center justify-center w-36 h-36 rounded-full border-4 border-purple-soft/30 bg-purple-soft/5">
              <div>
                <p className="font-heading text-4xl font-bold text-purple-soft">
                  {result.total_score}
                </p>
                <p className="text-sm text-gray-500">out of {result.max_score}</p>
              </div>
            </div>
            <p className="mt-4 font-heading text-xl font-bold">{result.verdict}</p>
            <p className="text-gray-600 mt-1 max-w-lg mx-auto">{result.summary}</p>
          </div>

          {/* Koota Breakdown */}
          <div className="card">
            <h2 className="font-heading text-2xl font-bold mb-4">Ashtakoot Breakdown</h2>
            <div className="space-y-3">
              {KOOTA_LABELS.map(({ key, label, max }) => {
                const score = result[key] as number;
                const pct = (score / max) * 100;
                return (
                  <div key={key}>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="font-medium">{label}</span>
                      <span className="text-gray-500">
                        {score} / {max}
                      </span>
                    </div>
                    <div className="w-full bg-gray-100 rounded-full h-2">
                      <div
                        className="bg-purple-soft h-2 rounded-full transition-all"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Mangal Dosha */}
          <div className="grid md:grid-cols-2 gap-4">
            <div className={`card-sacred text-center ${result.mangal_dosha_person1 ? "border-red-300" : ""}`}>
              <p className="text-sm text-gray-500">Person 1 — Mangal Dosha</p>
              <p className={`font-heading text-xl font-bold ${result.mangal_dosha_person1 ? "text-red-500" : "text-green-600"}`}>
                {result.mangal_dosha_person1 ? "Present" : "Absent"}
              </p>
            </div>
            <div className={`card-sacred text-center ${result.mangal_dosha_person2 ? "border-red-300" : ""}`}>
              <p className="text-sm text-gray-500">Person 2 — Mangal Dosha</p>
              <p className={`font-heading text-xl font-bold ${result.mangal_dosha_person2 ? "text-red-500" : "text-green-600"}`}>
                {result.mangal_dosha_person2 ? "Present" : "Absent"}
              </p>
            </div>
          </div>

          {/* AI Analysis */}
          {result.detailed_analysis && (
            <div className="card-sacred">
              <h2 className="font-heading text-2xl font-bold mb-4">AI Analysis</h2>
              <p className="text-gray-700 leading-relaxed whitespace-pre-line">
                {result.detailed_analysis}
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
