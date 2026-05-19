"""Panchang API — daily Vedic almanac."""

from datetime import datetime
from fastapi import APIRouter, HTTPException

from app.engine.calculator import VedicCalculator
from app.schemas.astrology import PanchangRequest, PanchangResponse
from app.services import ai_service

router = APIRouter()
calc = VedicCalculator()


@router.post("/", response_model=PanchangResponse)
async def get_panchang(req: PanchangRequest):
    """Calculate Panchang for a given date and location."""
    try:
        dt = datetime.strptime(req.date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(400, "Invalid date format. Use YYYY-MM-DD.")

    try:
        panchang = calc.calculate_panchang(dt, req.latitude, req.longitude)
    except Exception as e:
        raise HTTPException(500, f"Calculation error: {str(e)}")

    # AI interpretation (optional, non-blocking)
    auspicious = None
    inauspicious = None
    prediction = None

    return PanchangResponse(
        date=req.date,
        weekday=panchang.weekday,
        weekday_ruler=panchang.weekday_ruler,
        tithi=panchang.tithi,
        tithi_number=panchang.tithi_number,
        nakshatra=panchang.nakshatra,
        yoga=panchang.yoga,
        karana=panchang.karana,
        sunrise=panchang.sunrise.strftime("%H:%M"),
        sunset=panchang.sunset.strftime("%H:%M"),
        rahu_kaal_start=panchang.rahu_kaal_start.strftime("%H:%M"),
        rahu_kaal_end=panchang.rahu_kaal_end.strftime("%H:%M"),
        moon_sign=panchang.moon_sign,
        auspicious_activities=auspicious,
        inauspicious_activities=inauspicious,
        general_prediction=prediction,
    )
