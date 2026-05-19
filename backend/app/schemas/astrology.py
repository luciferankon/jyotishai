"""Pydantic schemas for astrology endpoints."""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


# ─── Requests ────────────────────────────────────────────────

class BirthDataRequest(BaseModel):
    """Birth details for Kundli generation."""
    date: str = Field(..., description="Birth date YYYY-MM-DD", examples=["1998-03-15"])
    time: str = Field(..., description="Birth time HH:MM (24h)", examples=["14:30"])
    latitude: float = Field(..., ge=-90, le=90, examples=[28.6139])
    longitude: float = Field(..., ge=-180, le=180, examples=[77.2090])
    timezone_offset: float = Field(..., ge=-12, le=14, description="Hours from UTC", examples=[5.5])
    name: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, max_length=100)


class CompatibilityRequest(BaseModel):
    """Birth details for two people for Kundli Milan."""
    person1: BirthDataRequest
    person2: BirthDataRequest


class PanchangRequest(BaseModel):
    """Request for daily Panchang."""
    date: str = Field(..., description="Date YYYY-MM-DD", examples=["2026-05-19"])
    latitude: float = Field(28.6139, ge=-90, le=90)
    longitude: float = Field(77.2090, ge=-180, le=180)
    timezone_offset: float = Field(5.5, ge=-12, le=14)


# ─── Response Sub-models ─────────────────────────────────────

class GrahaPositionResponse(BaseModel):
    name: str
    longitude: float
    sign: str
    sign_english: str
    degree_in_sign: float
    nakshatra: str
    pada: int
    is_retrograde: bool
    navamsa_sign: str


class HouseResponse(BaseModel):
    number: int
    sign: str
    planets: list[str]


class DashaPeriodResponse(BaseModel):
    lord: str
    start_date: datetime
    end_date: datetime
    years: float
    antardasha: list["DashaPeriodResponse"] = []


class KundliResponse(BaseModel):
    """Complete Kundli chart response."""
    # Lagna
    ayanamsa: float
    lagna_sign: str
    lagna_nakshatra: str

    # Planets & houses
    planets: list[GrahaPositionResponse]
    houses: list[HouseResponse]

    # Key positions
    moon_sign: str
    sun_sign: str
    dominant_planet: str

    # Dasha
    mahadasha: list[DashaPeriodResponse]

    # Navamsa
    navamsa_lagna_sign: str

    # AI-generated interpretation (filled by AI service)
    interpretation: Optional[str] = None
    personality_summary: Optional[str] = None


class PanchangResponse(BaseModel):
    """Daily Panchang response."""
    date: str
    weekday: str
    weekday_ruler: str
    tithi: str
    tithi_number: int
    nakshatra: str
    yoga: str
    karana: str
    sunrise: str
    sunset: str
    rahu_kaal_start: str
    rahu_kaal_end: str
    moon_sign: str

    # AI interpretation
    auspicious_activities: Optional[list[str]] = None
    inauspicious_activities: Optional[list[str]] = None
    general_prediction: Optional[str] = None


class CompatibilityResponse(BaseModel):
    """Kundli Milan / Ashtakoot response."""
    total_score: float
    max_score: float = 36.0
    percentage: float

    # Individual scores
    varna: float
    vashya: float
    tara: float
    yoni: float
    graha_maitri: float
    gana: float
    bhakoot: float
    nadi: float

    mangal_dosha_person1: bool
    mangal_dosha_person2: bool

    verdict: str  # "Excellent", "Good", "Average", "Below Average"
    summary: str

    # AI interpretation
    detailed_analysis: Optional[str] = None


class HoroscopeResponse(BaseModel):
    """Daily horoscope for a rashi."""
    sign: str
    sign_english: str
    date: str
    prediction: str
    lucky_number: Optional[int] = None
    lucky_color: Optional[str] = None
    mood: Optional[str] = None


class ChatMessage(BaseModel):
    """A single chat message."""
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str


class ChatRequest(BaseModel):
    """AI astrologer chat request."""
    message: str = Field(..., min_length=1, max_length=2000)
    kundli_id: Optional[str] = None
    language: str = Field("en", pattern="^(en|hi)$")
    history: list[ChatMessage] = []


class ChatResponse(BaseModel):
    """AI astrologer chat response."""
    reply: str
    suggestions: list[str] = []
