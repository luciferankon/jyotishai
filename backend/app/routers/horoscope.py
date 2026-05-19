"""Daily horoscope API — AI-generated Vedic predictions."""

from datetime import datetime, date
from fastapi import APIRouter, HTTPException, Query

from app.engine.calculator import VedicCalculator
from app.engine.constants import RASHIS, RASHI_ENGLISH
from app.schemas.astrology import HoroscopeResponse
from app.services import ai_service

router = APIRouter()
calc = VedicCalculator()

# In-memory cache (will be replaced with Redis later)
_horoscope_cache: dict[str, HoroscopeResponse] = {}


@router.get("/{sign_index}", response_model=HoroscopeResponse)
async def get_daily_horoscope(
    sign_index: int,
    target_date: str = Query(None, description="YYYY-MM-DD, defaults to today"),
    language: str = Query("en", pattern="^(en|hi)$"),
):
    """Get AI-generated daily Vedic horoscope for a rashi."""
    if not 0 <= sign_index <= 11:
        raise HTTPException(400, "sign_index must be 0-11")

    if target_date:
        try:
            dt = datetime.strptime(target_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(400, "Invalid date format. Use YYYY-MM-DD.")
    else:
        dt = datetime.now()
        target_date = dt.strftime("%Y-%m-%d")

    # Check cache
    cache_key = f"{sign_index}:{target_date}:{language}"
    if cache_key in _horoscope_cache:
        return _horoscope_cache[cache_key]

    sign = RASHIS[sign_index]
    sign_en = RASHI_ENGLISH[sign_index]

    # Get today's panchang for context
    try:
        panchang = calc.calculate_panchang(dt, 28.6139, 77.2090)  # Default to Delhi
        panchang_summary = (
            f"Tithi: {panchang.tithi}, Nakshatra: {panchang.nakshatra}, "
            f"Yoga: {panchang.yoga}, Karana: {panchang.karana}, "
            f"Moon in {panchang.moon_sign}"
        )
    except Exception:
        panchang_summary = f"Date: {target_date}"

    # Generate via AI
    try:
        result = await ai_service.generate_horoscope(sign, sign_en, panchang_summary, language)
    except Exception:
        result = {
            "prediction": f"Today is a day of reflection for {sign_en}. Focus on your inner strengths.",
            "lucky_number": 7,
            "lucky_color": "Gold",
            "mood": "Contemplative",
        }

    response = HoroscopeResponse(
        sign=sign,
        sign_english=sign_en,
        date=target_date,
        prediction=result.get("prediction", ""),
        lucky_number=result.get("lucky_number"),
        lucky_color=result.get("lucky_color"),
        mood=result.get("mood"),
    )

    _horoscope_cache[cache_key] = response
    return response


@router.get("/", response_model=list[HoroscopeResponse])
async def get_all_horoscopes(
    target_date: str = Query(None, description="YYYY-MM-DD"),
    language: str = Query("en", pattern="^(en|hi)$"),
):
    """Get daily horoscopes for all 12 rashis."""
    results = []
    for i in range(12):
        horoscope = await get_daily_horoscope(i, target_date, language)
        results.append(horoscope)
    return results
