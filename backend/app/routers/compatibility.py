"""Kundli Milan / Compatibility API — Ashtakoot Guna matching."""

from datetime import datetime
from fastapi import APIRouter, HTTPException

from app.engine.calculator import VedicCalculator
from app.engine.constants import RASHIS, RASHI_ENGLISH
from app.schemas.astrology import CompatibilityRequest, CompatibilityResponse
from app.services import ai_service

router = APIRouter()
calc = VedicCalculator()


def _get_verdict(score: float) -> str:
    if score >= 28:
        return "Excellent"
    elif score >= 21:
        return "Good"
    elif score >= 14:
        return "Average"
    else:
        return "Below Average"


@router.post("/match", response_model=CompatibilityResponse)
async def calculate_compatibility(req: CompatibilityRequest):
    """Calculate Ashtakoot (Guna Milan) compatibility between two birth charts."""
    # Parse birth data for both people
    try:
        dt1 = datetime.strptime(f"{req.person1.date} {req.person1.time}", "%Y-%m-%d %H:%M")
        dt2 = datetime.strptime(f"{req.person2.date} {req.person2.time}", "%Y-%m-%d %H:%M")
    except ValueError:
        raise HTTPException(400, "Invalid date/time format. Use YYYY-MM-DD and HH:MM.")

    try:
        chart1 = calc.generate_kundli(dt1, req.person1.latitude, req.person1.longitude, req.person1.timezone_offset)
        chart2 = calc.generate_kundli(dt2, req.person2.latitude, req.person2.longitude, req.person2.timezone_offset)
    except Exception as e:
        raise HTTPException(500, f"Calculation error: {str(e)}")

    # Find Moon nakshatra and sign for each person
    moon1 = next((p for p in chart1.planets if p.name == "Moon"), None)
    moon2 = next((p for p in chart2.planets if p.name == "Moon"), None)
    if not moon1 or not moon2:
        raise HTTPException(500, "Could not calculate Moon position.")

    try:
        result = calc.calculate_compatibility(
            moon1.nakshatra_index, moon1.sign_index,
            moon2.nakshatra_index, moon2.sign_index,
            chart1.houses, chart2.houses,
        )
    except Exception as e:
        raise HTTPException(500, f"Compatibility calculation error: {str(e)}")

    verdict = _get_verdict(result.total_score)
    percentage = round((result.total_score / 36) * 100, 1)

    # AI interpretation
    detailed = None
    try:
        summary = (
            f"Total Score: {result.total_score}/36 ({percentage}%)\n"
            f"Varna: {result.varna}/1, Vashya: {result.vashya}/2, Tara: {result.tara}/3\n"
            f"Yoni: {result.yoni}/4, Graha Maitri: {result.graha_maitri}/5, Gana: {result.gana}/6\n"
            f"Bhakoot: {result.bhakoot}/7, Nadi: {result.nadi}/8\n"
            f"Mangal Dosha — Person 1: {result.mangal_dosha_person1}, Person 2: {result.mangal_dosha_person2}\n"
            f"Person 1 Moon: {RASHIS[moon1.sign_index]} ({moon1.nakshatra})\n"
            f"Person 2 Moon: {RASHIS[moon2.sign_index]} ({moon2.nakshatra})"
        )
        detailed = await ai_service.interpret_compatibility(summary)
    except Exception:
        pass

    return CompatibilityResponse(
        total_score=result.total_score,
        percentage=percentage,
        varna=result.varna,
        vashya=result.vashya,
        tara=result.tara,
        yoni=result.yoni,
        graha_maitri=result.graha_maitri,
        gana=result.gana,
        bhakoot=result.bhakoot,
        nadi=result.nadi,
        mangal_dosha_person1=result.mangal_dosha_person1,
        mangal_dosha_person2=result.mangal_dosha_person2,
        verdict=verdict,
        summary=result.summary,
        detailed_analysis=detailed,
    )
