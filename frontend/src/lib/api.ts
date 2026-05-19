/**
 * JyotishAI API client — talks to FastAPI backend.
 * In dev, Next.js rewrites /api/* to localhost:8000/api/*
 */

const BASE = "/api/v1";

async function fetchAPI<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "API error");
  }
  return res.json();
}

// ─── Types ────────────────────────────────────────────────

export interface GrahaPosition {
  name: string;
  longitude: number;
  sign: string;
  sign_english: string;
  degree_in_sign: number;
  nakshatra: string;
  pada: number;
  is_retrograde: boolean;
  navamsa_sign: string;
}

export interface House {
  number: number;
  sign: string;
  planets: string[];
}

export interface DashaPeriod {
  lord: string;
  start_date: string;
  end_date: string;
  years: number;
  antardasha: DashaPeriod[];
}

export interface KundliResponse {
  ayanamsa: number;
  lagna_sign: string;
  lagna_nakshatra: string;
  planets: GrahaPosition[];
  houses: House[];
  moon_sign: string;
  sun_sign: string;
  dominant_planet: string;
  mahadasha: DashaPeriod[];
  navamsa_lagna_sign: string;
  interpretation: string | null;
  personality_summary: string | null;
}

export interface PanchangResponse {
  date: string;
  weekday: string;
  weekday_ruler: string;
  tithi: string;
  tithi_number: number;
  nakshatra: string;
  yoga: string;
  karana: string;
  sunrise: string;
  sunset: string;
  rahu_kaal_start: string;
  rahu_kaal_end: string;
  moon_sign: string;
}

export interface HoroscopeResponse {
  sign: string;
  sign_english: string;
  date: string;
  prediction: string;
  lucky_number: number | null;
  lucky_color: string | null;
  mood: string | null;
}

export interface CompatibilityResponse {
  total_score: number;
  max_score: number;
  percentage: number;
  varna: number;
  vashya: number;
  tara: number;
  yoni: number;
  graha_maitri: number;
  gana: number;
  bhakoot: number;
  nadi: number;
  mangal_dosha_person1: boolean;
  mangal_dosha_person2: boolean;
  verdict: string;
  summary: string;
  detailed_analysis: string | null;
}

export interface ChatResponse {
  reply: string;
  suggestions: string[];
}

// ─── API Functions ────────────────────────────────────────

export async function generateKundli(data: {
  date: string;
  time: string;
  latitude: number;
  longitude: number;
  timezone_offset: number;
  name?: string;
}) {
  return fetchAPI<KundliResponse>("/astrology/kundli", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function getPanchang(data: {
  date: string;
  latitude?: number;
  longitude?: number;
  timezone_offset?: number;
}) {
  return fetchAPI<PanchangResponse>("/panchang/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function getHoroscope(signIndex: number, date?: string) {
  const params = date ? `?target_date=${date}` : "";
  return fetchAPI<HoroscopeResponse>(`/horoscope/${signIndex}${params}`);
}

export async function getAllHoroscopes(date?: string) {
  const params = date ? `?target_date=${date}` : "";
  return fetchAPI<HoroscopeResponse[]>(`/horoscope/${params}`);
}

export async function calculateCompatibility(person1: {
  date: string;
  time: string;
  latitude: number;
  longitude: number;
  timezone_offset: number;
}, person2: {
  date: string;
  time: string;
  latitude: number;
  longitude: number;
  timezone_offset: number;
}) {
  return fetchAPI<CompatibilityResponse>("/compatibility/match", {
    method: "POST",
    body: JSON.stringify({ person1, person2 }),
  });
}

export async function chatWithAstrologer(data: {
  message: string;
  language?: string;
  history?: { role: string; content: string }[];
}) {
  return fetchAPI<ChatResponse>("/chat/ask", {
    method: "POST",
    body: JSON.stringify(data),
  });
}
