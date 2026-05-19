"""Kundli generation API — the core of JyotishAI."""

from datetime import datetime
from fastapi import APIRouter, HTTPException

from app.engine.calculator import VedicCalculator
from app.engine.constants import RASHIS, RASHI_ENGLISH
from app.schemas.astrology import (
    BirthDataRequest, KundliResponse,
    GrahaPositionResponse, HouseResponse, DashaPeriodResponse,
)
from app.services import ai_service

router = APIRouter()
calc = VedicCalculator()


def _format_dasha(dp) -> DashaPeriodResponse:
    return DashaPeriodResponse(
        lord=dp.lord,
        start_date=dp.start_date,
        end_date=dp.end_date,
        years=round(dp.years, 2),
        antardasha=[_format_dasha(a) for a in dp.antardasha],
    )


def _chart_summary(chart) -> str:
    """Create a text summary of the chart for AI interpretation."""
    lines = [
        f"Lagna (Ascendant): {chart.lagna_sign} ({RASHI_ENGLISH[chart.lagna_sign_index]}), Nakshatra: {chart.lagna_nakshatra}",
        f"Moon Sign: {RASHIS[chart.moon_sign_index]} ({RASHI_ENGLISH[chart.moon_sign_index]})",
        f"Sun Sign: {RASHIS[chart.sun_sign_index]} ({RASHI_ENGLISH[chart.sun_sign_index]})",
        f"Dominant Planet: {chart.dominant_planet}",
        f"Navamsa Lagna: {chart.navamsa_lagna_sign}",
        "",
        "Planetary Positions:",
    ]
    for p in chart.planets:
        retro = " (R)" if p.is_retrograde else ""
        lines.append(f"  {p.name}: {p.sign} {p.degree_in_sign:.1f}° — {p.nakshatra} Pada {p.pada}{retro}")

    lines.append("")
    lines.append("Houses:")
    for h in chart.houses:
        planets_str = ", ".join(h.planets) if h.planets else "Empty"
        lines.append(f"  House {h.number}: {h.sign} — {planets_str}")

    if chart.mahadasha:
        current = chart.mahadasha[0]
        for md in chart.mahadasha:
            if md.start_date <= datetime.utcnow() <= md.end_date:
                current = md
                break
        lines.append(f"\nCurrent Mahadasha: {current.lord} ({current.start_date.strftime('%Y-%m-%d')} to {current.end_date.strftime('%Y-%m-%d')})")

    return "\n".join(lines)


@router.post("/kundli", response_model=KundliResponse)
async def generate_kundli(req: BirthDataRequest):
    """Generate a complete Vedic birth chart (Kundli)."""
    try:
        birth_dt = datetime.strptime(f"{req.date} {req.time}", "%Y-%m-%d %H:%M")
    except ValueError:
        raise HTTPException(400, "Invalid date/time format. Use YYYY-MM-DD and HH:MM.")

    try:
        chart = calc.generate_kundli(birth_dt, req.latitude, req.longitude, req.timezone_offset)
    except Exception as e:
        raise HTTPException(500, f"Calculation error: {str(e)}")

    # Build response
    planets = [
        GrahaPositionResponse(
            name=p.name, longitude=round(p.longitude, 4), sign=p.sign,
            sign_english=p.sign_english, degree_in_sign=round(p.degree_in_sign, 2),
            nakshatra=p.nakshatra, pada=p.pada, is_retrograde=p.is_retrograde,
            navamsa_sign=p.navamsa_sign,
        )
        for p in chart.planets
    ]
    houses = [HouseResponse(number=h.number, sign=h.sign, planets=h.planets) for h in chart.houses]
    mahadasha = [_format_dasha(md) for md in chart.mahadasha]

    # AI interpretation (non-blocking — don't fail if AI is down)
    interpretation = None
    personality = None
    try:
        summary = _chart_summary(chart)
        interpretation = await ai_service.interpret_kundli(summary)
        # Split into personality + detailed
        if interpretation and len(interpretation) > 200:
            sentences = interpretation.split(". ")
            mid = len(sentences) // 3
            personality = ". ".join(sentences[:mid]) + "."
    except Exception:
        pass

    return KundliResponse(
        ayanamsa=round(chart.ayanamsa, 6),
        lagna_sign=chart.lagna_sign,
        lagna_nakshatra=chart.lagna_nakshatra,
        planets=planets,
        houses=houses,
        moon_sign=RASHIS[chart.moon_sign_index],
        sun_sign=RASHIS[chart.sun_sign_index],
        dominant_planet=chart.dominant_planet,
        mahadasha=mahadasha,
        navamsa_lagna_sign=chart.navamsa_lagna_sign,
        interpretation=interpretation,
        personality_summary=personality,
    )
