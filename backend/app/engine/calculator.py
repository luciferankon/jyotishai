"""Core Vedic astrology calculator using Swiss Ephemeris (pyswisseph).

This is the foundation of JyotishAI. ALL calculations use:
- Swiss Ephemeris (pyswisseph) — non-negotiable
- Lahiri/Chitrapaksha ayanamsa
- Whole Sign house system
"""

import swisseph as swe
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field

from app.engine.constants import (
    RASHIS, RASHI_ENGLISH, NAKSHATRAS, NAKSHATRA_SPAN, PADA_SPAN,
    GRAHA_SE_IDS, GRAHAS, NAVAMSA_START,
    NAKSHATRA_LORDS, DASHA_YEARS, DASHA_SEQUENCE, TOTAL_DASHA_YEARS,
    VARNA_ORDER, YONI, GANA, NADI,
)


# ─── Data Classes ─────────────────────────────────────────────

@dataclass
class GrahaPosition:
    """Position of a single graha (planet)."""
    name: str
    longitude: float  # Sidereal longitude (0-360)
    sign_index: int  # 0-11
    sign: str  # Rashi name
    sign_english: str
    degree_in_sign: float  # 0-30
    nakshatra_index: int  # 0-26
    nakshatra: str
    pada: int  # 1-4
    is_retrograde: bool
    navamsa_sign_index: int
    navamsa_sign: str


@dataclass
class HouseData:
    """Data for a single house (bhava)."""
    number: int  # 1-12
    sign_index: int
    sign: str
    planets: list[str] = field(default_factory=list)


@dataclass
class DashaPeriod:
    """A single Mahadasha or Antardasha period."""
    lord: str
    start_date: datetime
    end_date: datetime
    years: float
    antardasha: list["DashaPeriod"] = field(default_factory=list)


@dataclass
class KundliChart:
    """Complete Vedic birth chart."""
    # Input
    datetime_utc: datetime
    latitude: float
    longitude: float
    timezone_offset: float  # hours from UTC

    # Calculated
    ayanamsa: float
    lagna_longitude: float
    lagna_sign_index: int
    lagna_sign: str
    lagna_nakshatra: str
    lagna_nakshatra_index: int

    planets: list[GrahaPosition]
    houses: list[HouseData]
    moon_sign_index: int
    sun_sign_index: int
    dominant_planet: str

    # Dasha
    mahadasha: list[DashaPeriod]

    # Navamsa
    navamsa_lagna_sign_index: int
    navamsa_lagna_sign: str


@dataclass
class PanchangData:
    """Daily Panchang for a location."""
    date: datetime
    weekday: str
    weekday_ruler: str
    tithi: str
    tithi_number: int
    nakshatra: str
    nakshatra_index: int
    yoga: str
    karana: str
    sunrise: datetime
    sunset: datetime
    rahu_kaal_start: datetime
    rahu_kaal_end: datetime
    moon_sign: str
    moon_sign_index: int


@dataclass
class CompatibilityResult:
    """Ashtakoot (Guna Milan) compatibility result."""
    total_score: float  # out of 36
    varna: float  # max 1
    vashya: float  # max 2
    tara: float  # max 3
    yoni: float  # max 4
    graha_maitri: float  # max 5
    gana: float  # max 6
    bhakoot: float  # max 7
    nadi: float  # max 8
    mangal_dosha_person1: bool
    mangal_dosha_person2: bool
    summary: str


# ─── Core Calculator ──────────────────────────────────────────

class VedicCalculator:
    """Vedic astrology calculation engine.

    Uses Swiss Ephemeris with Lahiri ayanamsa and Whole Sign houses.
    """

    def __init__(self):
        swe.set_ephe_path(None)  # Use built-in ephemeris
        swe.set_sid_mode(swe.SIDM_LAHIRI)  # Chitrapaksha ayanamsa — mandatory

    def _to_julian_day(self, dt: datetime) -> float:
        """Convert datetime to Julian Day number."""
        return swe.julday(
            dt.year, dt.month, dt.day,
            dt.hour + dt.minute / 60.0 + dt.second / 3600.0
        )

    def _get_ayanamsa(self, jd: float) -> float:
        """Get Lahiri ayanamsa for a given Julian Day."""
        return swe.get_ayanamsa(jd)

    def _get_sidereal_longitude(self, tropical_lon: float, ayanamsa: float) -> float:
        """Convert tropical longitude to sidereal."""
        sid = tropical_lon - ayanamsa
        if sid < 0:
            sid += 360.0
        return sid

    def _lon_to_sign(self, longitude: float) -> int:
        """Get sign index (0-11) from sidereal longitude."""
        return int(longitude / 30.0) % 12

    def _lon_to_degree_in_sign(self, longitude: float) -> float:
        """Get degree within sign (0-30) from longitude."""
        return longitude % 30.0

    def _lon_to_nakshatra(self, longitude: float) -> tuple[int, int]:
        """Get nakshatra index (0-26) and pada (1-4) from longitude."""
        nak_index = int(longitude / NAKSHATRA_SPAN) % 27
        degree_in_nak = longitude % NAKSHATRA_SPAN
        pada = int(degree_in_nak / PADA_SPAN) + 1
        if pada > 4:
            pada = 4
        return nak_index, pada

    def _get_navamsa_sign(self, longitude: float) -> int:
        """Calculate Navamsa (D9) sign for a given sidereal longitude."""
        sign_index = self._lon_to_sign(longitude)
        degree_in_sign = self._lon_to_degree_in_sign(longitude)
        navamsa_number = int(degree_in_sign / (30.0 / 9.0))  # 0-8 within sign
        navamsa_sign = (NAVAMSA_START[sign_index] + navamsa_number) % 12
        return navamsa_sign

    def _calculate_planet(self, planet_id: int, jd: float, ayanamsa: float,
                          name: str) -> GrahaPosition:
        """Calculate position of a single planet."""
        result, ret_flag = swe.calc_ut(jd, planet_id)
        tropical_lon = result[0]
        speed = result[3]

        sidereal_lon = self._get_sidereal_longitude(tropical_lon, ayanamsa)
        sign_index = self._lon_to_sign(sidereal_lon)
        nak_index, pada = self._lon_to_nakshatra(sidereal_lon)
        navamsa_sign = self._get_navamsa_sign(sidereal_lon)

        return GrahaPosition(
            name=name,
            longitude=round(sidereal_lon, 4),
            sign_index=sign_index,
            sign=RASHIS[sign_index],
            sign_english=RASHI_ENGLISH[sign_index],
            degree_in_sign=round(self._lon_to_degree_in_sign(sidereal_lon), 4),
            nakshatra_index=nak_index,
            nakshatra=NAKSHATRAS[nak_index],
            pada=pada,
            is_retrograde=speed < 0,
            navamsa_sign_index=navamsa_sign,
            navamsa_sign=RASHIS[navamsa_sign],
        )

    def _calculate_lagna(self, jd: float, lat: float, lon: float,
                         ayanamsa: float) -> tuple[float, int]:
        """Calculate Ascendant (Lagna) using Whole Sign system."""
        # swe.houses returns cusps and ascmc (asc, mc, etc.)
        cusps, ascmc = swe.houses(jd, lat, lon, b'W')  # 'W' = Whole Sign
        tropical_asc = ascmc[0]
        sidereal_asc = self._get_sidereal_longitude(tropical_asc, ayanamsa)
        sign_index = self._lon_to_sign(sidereal_asc)
        return sidereal_asc, sign_index

    def _build_houses(self, lagna_sign_index: int, planets: list[GrahaPosition]) -> list[HouseData]:
        """Build 12 houses using Whole Sign system (house 1 = lagna sign)."""
        houses = []
        for i in range(12):
            sign_idx = (lagna_sign_index + i) % 12
            house = HouseData(
                number=i + 1,
                sign_index=sign_idx,
                sign=RASHIS[sign_idx],
            )
            # Place planets in houses
            for p in planets:
                if p.sign_index == sign_idx:
                    house.planets.append(p.name)
            houses.append(house)
        return houses

    def _determine_dominant_planet(self, planets: list[GrahaPosition],
                                   lagna_sign_index: int) -> str:
        """Determine the dominant/strongest planet in the chart.

        Simple heuristic: lord of lagna > lord of moon sign > planets in kendra.
        """
        sign_lords = {
            0: "Mars", 1: "Venus", 2: "Mercury", 3: "Moon",
            4: "Sun", 5: "Mercury", 6: "Venus", 7: "Mars",
            8: "Jupiter", 9: "Saturn", 10: "Saturn", 11: "Jupiter",
        }
        return sign_lords.get(lagna_sign_index, "Sun")

    # ─── Vimshottari Dasha ────────────────────────────────────

    def calculate_dasha(self, moon_longitude: float,
                        birth_dt: datetime) -> list[DashaPeriod]:
        """Calculate Vimshottari Mahadasha sequence from Moon's nakshatra."""
        nak_index, pada = self._lon_to_nakshatra(moon_longitude)
        birth_lord = NAKSHATRA_LORDS[nak_index]

        # Calculate elapsed portion of first dasha
        degree_in_nak = moon_longitude % NAKSHATRA_SPAN
        fraction_elapsed = degree_in_nak / NAKSHATRA_SPAN
        first_dasha_years = DASHA_YEARS[birth_lord]
        remaining_years = first_dasha_years * (1 - fraction_elapsed)

        # Find starting index in dasha sequence
        start_idx = DASHA_SEQUENCE.index(birth_lord)

        mahadashas = []
        current_date = birth_dt

        for i in range(9):  # 9 mahadashas cover full 120-year cycle
            lord_idx = (start_idx + i) % 9
            lord = DASHA_SEQUENCE[lord_idx]
            years = remaining_years if i == 0 else DASHA_YEARS[lord]
            end_date = current_date + timedelta(days=years * 365.25)

            md = DashaPeriod(
                lord=lord,
                start_date=current_date,
                end_date=end_date,
                years=round(years, 2),
            )

            # Calculate Antardashas within this Mahadasha
            md.antardasha = self._calculate_antardasha(lord, current_date, years)

            mahadashas.append(md)
            current_date = end_date

        return mahadashas

    def _calculate_antardasha(self, maha_lord: str, start: datetime,
                              maha_years: float) -> list[DashaPeriod]:
        """Calculate Antardasha periods within a Mahadasha."""
        start_idx = DASHA_SEQUENCE.index(maha_lord)
        antardashas = []
        current = start

        for i in range(9):
            lord_idx = (start_idx + i) % 9
            lord = DASHA_SEQUENCE[lord_idx]
            # Antardasha duration = (Maha years × Antar years) / Total years
            antar_years = (maha_years * DASHA_YEARS[lord]) / TOTAL_DASHA_YEARS
            end = current + timedelta(days=antar_years * 365.25)

            antardashas.append(DashaPeriod(
                lord=lord,
                start_date=current,
                end_date=end,
                years=round(antar_years, 2),
            ))
            current = end

        return antardashas

    # ─── Mangal Dosha ─────────────────────────────────────────

    def check_mangal_dosha(self, houses: list[HouseData]) -> bool:
        """Check for Mangal Dosha (Mars in 1st, 2nd, 4th, 7th, 8th, or 12th house).

        Note: This is the basic check. Exceptions (e.g., Mars in own sign,
        Jupiter aspect) should be added for nuanced results.
        """
        dosha_houses = {1, 2, 4, 7, 8, 12}
        for house in houses:
            if house.number in dosha_houses and "Mars" in house.planets:
                return True
        return False

    # ─── Ashtakoot Compatibility ──────────────────────────────

    def calculate_compatibility(self, moon_nak1: int, moon_sign1: int,
                                moon_nak2: int, moon_sign2: int,
                                houses1: list[HouseData],
                                houses2: list[HouseData]) -> CompatibilityResult:
        """Calculate Ashtakoot (Guna Milan) score out of 36."""

        # 1. Varna (max 1)
        v1 = VARNA_ORDER.get(RASHIS[moon_sign1], 0)
        v2 = VARNA_ORDER.get(RASHIS[moon_sign2], 0)
        varna = 1.0 if v1 >= v2 else 0.0

        # 2. Vashya (max 2) — simplified
        vashya = 1.0  # Simplified; full lookup table needed for production

        # 3. Tara (max 3)
        tara_diff = (moon_nak2 - moon_nak1) % 27
        tara_group = (tara_diff % 9) + 1
        tara = 3.0 if tara_group in (1, 2, 4, 6, 8) else 1.5 if tara_group in (3, 5, 7) else 0.0

        # 4. Yoni (max 4)
        y1, y2 = YONI[moon_nak1], YONI[moon_nak2]
        yoni = 4.0 if y1 == y2 else 2.0

        # 5. Graha Maitri (max 5) — based on moon sign lords
        sign_lords = [
            "Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
            "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter",
        ]
        lord1, lord2 = sign_lords[moon_sign1], sign_lords[moon_sign2]
        graha_maitri = 5.0 if lord1 == lord2 else 3.0

        # 6. Gana (max 6)
        g1, g2 = GANA[moon_nak1], GANA[moon_nak2]
        if g1 == g2:
            gana = 6.0
        elif {g1, g2} == {"Deva", "Manushya"}:
            gana = 3.0
        else:
            gana = 0.0

        # 7. Bhakoot (max 7) — based on sign distance
        diff = (moon_sign2 - moon_sign1) % 12
        bhakoot_bad = {5, 6, 7, 11}  # 6/8 and 2/12 combinations
        bhakoot = 0.0 if diff in bhakoot_bad else 7.0

        # 8. Nadi (max 8)
        n1, n2 = NADI[moon_nak1], NADI[moon_nak2]
        nadi = 8.0 if n1 != n2 else 0.0

        total = varna + vashya + tara + yoni + graha_maitri + gana + bhakoot + nadi

        # Mangal Dosha
        mangal1 = self.check_mangal_dosha(houses1)
        mangal2 = self.check_mangal_dosha(houses2)

        # Generate summary
        if total >= 28:
            summary = "Excellent compatibility. The stars strongly favour this union."
        elif total >= 21:
            summary = "Good compatibility with strong foundations for a harmonious relationship."
        elif total >= 14:
            summary = "Moderate compatibility. Some areas need understanding and adjustment."
        else:
            summary = "Challenging compatibility. Conscious effort and mutual respect are key."

        return CompatibilityResult(
            total_score=total,
            varna=varna, vashya=vashya, tara=tara, yoni=yoni,
            graha_maitri=graha_maitri, gana=gana, bhakoot=bhakoot, nadi=nadi,
            mangal_dosha_person1=mangal1,
            mangal_dosha_person2=mangal2,
            summary=summary,
        )

    # ─── Panchang ─────────────────────────────────────────────

    def calculate_panchang(self, date: datetime, lat: float, lon: float) -> PanchangData:
        """Calculate daily Panchang for a given date and location."""
        jd = self._to_julian_day(date)
        ayanamsa = self._get_ayanamsa(jd)

        # Sunrise/Sunset
        sunrise_jd = swe.rise_trans(
            jd, swe.SUN, geopos=(lon, lat, 0),
            rsmi=swe.CALC_RISE | swe.BIT_DISC_CENTER
        )[1][0]
        sunset_jd = swe.rise_trans(
            jd, swe.SUN, geopos=(lon, lat, 0),
            rsmi=swe.CALC_SET | swe.BIT_DISC_CENTER
        )[1][0]

        sunrise_dt = self._jd_to_datetime(sunrise_jd)
        sunset_dt = self._jd_to_datetime(sunset_jd)

        # Moon position for nakshatra and sign
        moon = self._calculate_planet(swe.MOON, jd, ayanamsa, "Moon")

        # Sun position for tithi
        sun = self._calculate_planet(swe.SUN, jd, ayanamsa, "Sun")

        # Tithi (angular distance Moon - Sun) / 12
        tithi_angle = (moon.longitude - sun.longitude) % 360
        tithi_num = int(tithi_angle / 12.0) + 1
        tithi_names = [
            "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
            "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
            "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima",
            "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
            "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
            "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Amavasya",
        ]
        paksha = "Shukla" if tithi_num <= 15 else "Krishna"
        tithi_idx = (tithi_num - 1) % 30
        tithi_name = f"{paksha} {tithi_names[tithi_idx]}"

        # Yoga (Sun + Moon longitudes) / (13°20')
        yoga_angle = (sun.longitude + moon.longitude) % 360
        yoga_num = int(yoga_angle / NAKSHATRA_SPAN) + 1
        yoga_names = [
            "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana",
            "Atiganda", "Sukarma", "Dhriti", "Shoola", "Ganda",
            "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra",
            "Siddhi", "Vyatipata", "Variyan", "Parigha", "Shiva",
            "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma",
            "Indra", "Vaidhriti",
        ]
        yoga_name = yoga_names[(yoga_num - 1) % 27]

        # Karana (half-tithi)
        karana_num = int(tithi_angle / 6.0) + 1
        karana_names = [
            "Bava", "Balava", "Kaulava", "Taitila", "Garija",
            "Vanija", "Vishti", "Shakuni", "Chatushpada", "Naga", "Kimstughna",
        ]
        karana_name = karana_names[(karana_num - 1) % 11]

        # Rahu Kaal (approximate — varies by weekday)
        weekday = date.weekday()  # 0=Monday in Python, but we need 0=Sunday
        # Adjust: Python Monday=0, we need Sunday=0
        adjusted_weekday = (weekday + 1) % 7
        rahu_kaal_slots = [8, 2, 7, 5, 6, 4, 3]  # slot number for Sun-Sat
        slot = rahu_kaal_slots[adjusted_weekday]
        day_duration = (sunset_jd - sunrise_jd) * 24  # hours
        slot_duration = day_duration / 8
        rahu_start = sunrise_dt + timedelta(hours=slot_duration * (slot - 1))
        rahu_end = rahu_start + timedelta(hours=slot_duration)

        return PanchangData(
            date=date,
            weekday=["Sunday", "Monday", "Tuesday", "Wednesday",
                     "Thursday", "Friday", "Saturday"][adjusted_weekday],
            weekday_ruler=["Sun", "Moon", "Mars", "Mercury",
                          "Jupiter", "Venus", "Saturn"][adjusted_weekday],
            tithi=tithi_name,
            tithi_number=tithi_num,
            nakshatra=moon.nakshatra,
            nakshatra_index=moon.nakshatra_index,
            yoga=yoga_name,
            karana=karana_name,
            sunrise=sunrise_dt,
            sunset=sunset_dt,
            rahu_kaal_start=rahu_start,
            rahu_kaal_end=rahu_end,
            moon_sign=moon.sign,
            moon_sign_index=moon.sign_index,
        )

    def _jd_to_datetime(self, jd: float) -> datetime:
        """Convert Julian Day to datetime."""
        year, month, day, hour_frac = swe.revjul(jd)
        hours = int(hour_frac)
        minutes = int((hour_frac - hours) * 60)
        seconds = int(((hour_frac - hours) * 60 - minutes) * 60)
        return datetime(year, month, day, hours, minutes, seconds)

    # ─── Full Kundli Generation ───────────────────────────────

    def generate_kundli(self, birth_dt: datetime, lat: float, lon: float,
                        tz_offset: float = 5.5) -> KundliChart:
        """Generate a complete Vedic birth chart.

        Args:
            birth_dt: Birth datetime in LOCAL time
            lat: Birth latitude
            lon: Birth longitude
            tz_offset: Timezone offset from UTC (default 5.5 for IST)

        Returns:
            Complete KundliChart with all calculated data
        """
        # Convert to UTC
        utc_dt = birth_dt - timedelta(hours=tz_offset)
        jd = self._to_julian_day(utc_dt)
        ayanamsa = self._get_ayanamsa(jd)

        # Calculate Lagna
        lagna_lon, lagna_sign_idx = self._calculate_lagna(jd, lat, lon, ayanamsa)
        lagna_nak_idx, _ = self._lon_to_nakshatra(lagna_lon)

        # Calculate all planets
        planets = []
        for name, planet_id in GRAHA_SE_IDS.items():
            planet = self._calculate_planet(planet_id, jd, ayanamsa, name)
            planets.append(planet)

        # Calculate Ketu (180° from Rahu)
        rahu = next(p for p in planets if p.name == "Rahu")
        ketu_lon = (rahu.longitude + 180.0) % 360.0
        ketu_sign = self._lon_to_sign(ketu_lon)
        ketu_nak, ketu_pada = self._lon_to_nakshatra(ketu_lon)
        ketu_navamsa = self._get_navamsa_sign(ketu_lon)
        planets.append(GrahaPosition(
            name="Ketu",
            longitude=round(ketu_lon, 4),
            sign_index=ketu_sign,
            sign=RASHIS[ketu_sign],
            sign_english=RASHI_ENGLISH[ketu_sign],
            degree_in_sign=round(self._lon_to_degree_in_sign(ketu_lon), 4),
            nakshatra_index=ketu_nak,
            nakshatra=NAKSHATRAS[ketu_nak],
            pada=ketu_pada,
            is_retrograde=True,  # Ketu is always retrograde
            navamsa_sign_index=ketu_navamsa,
            navamsa_sign=RASHIS[ketu_navamsa],
        ))

        # Build houses (Whole Sign)
        houses = self._build_houses(lagna_sign_idx, planets)

        # Moon and Sun sign
        moon = next(p for p in planets if p.name == "Moon")
        sun = next(p for p in planets if p.name == "Sun")

        # Dominant planet
        dominant = self._determine_dominant_planet(planets, lagna_sign_idx)

        # Dasha
        mahadasha = self.calculate_dasha(moon.longitude, birth_dt)

        # Navamsa Lagna
        navamsa_lagna = self._get_navamsa_sign(lagna_lon)

        return KundliChart(
            datetime_utc=utc_dt,
            latitude=lat,
            longitude=lon,
            timezone_offset=tz_offset,
            ayanamsa=round(ayanamsa, 4),
            lagna_longitude=round(lagna_lon, 4),
            lagna_sign_index=lagna_sign_idx,
            lagna_sign=RASHIS[lagna_sign_idx],
            lagna_nakshatra=NAKSHATRAS[lagna_nak_idx],
            lagna_nakshatra_index=lagna_nak_idx,
            planets=planets,
            houses=houses,
            moon_sign_index=moon.sign_index,
            sun_sign_index=sun.sign_index,
            dominant_planet=dominant,
            mahadasha=mahadasha,
            navamsa_lagna_sign_index=navamsa_lagna,
            navamsa_lagna_sign=RASHIS[navamsa_lagna],
        )
