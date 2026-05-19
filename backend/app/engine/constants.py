"""Vedic astrology constants and lookup tables."""

# ─── Rashis (Signs) ────────────────────────────────────────────
RASHIS = [
    "Mesha",      # Aries
    "Vrishabha",  # Taurus
    "Mithuna",    # Gemini
    "Karka",      # Cancer
    "Simha",      # Leo
    "Kanya",      # Virgo
    "Tula",       # Libra
    "Vrischika",  # Scorpio
    "Dhanu",      # Sagittarius
    "Makara",     # Capricorn
    "Kumbha",     # Aquarius
    "Meena",      # Pisces
]

RASHI_ENGLISH = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

# ─── Nakshatras ────────────────────────────────────────────────
NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Moola", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta",
    "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]

NAKSHATRA_SPAN = 13.333333333  # degrees (360/27)
PADA_SPAN = 3.333333333  # degrees (13.333.../4)

# ─── Nakshatra Lords (for Vimshottari Dasha) ──────────────────
NAKSHATRA_LORDS = [
    "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu",
    "Jupiter", "Saturn", "Mercury",  # repeats 3 times for 27 nakshatras
    "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu",
    "Jupiter", "Saturn", "Mercury",
    "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu",
    "Jupiter", "Saturn", "Mercury",
]

# ─── Vimshottari Dasha Periods (years) ────────────────────────
DASHA_YEARS = {
    "Ketu": 7,
    "Venus": 20,
    "Sun": 6,
    "Moon": 10,
    "Mars": 7,
    "Rahu": 18,
    "Jupiter": 16,
    "Saturn": 19,
    "Mercury": 17,
}

# Dasha sequence (fixed order)
DASHA_SEQUENCE = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
TOTAL_DASHA_YEARS = 120  # sum of all dasha periods

# ─── Grahas (Planets) ─────────────────────────────────────────
GRAHAS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]

# Swiss Ephemeris planet IDs
import swisseph as swe

GRAHA_SE_IDS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
    "Rahu": swe.MEAN_NODE,  # Mean Rahu
}

# ─── Ashtakoot (Guna Milan) Constants ─────────────────────────
# Varna (caste) — max 1 point
VARNA_ORDER = {
    "Mesha": 0, "Simha": 0, "Dhanu": 0,       # Kshatriya
    "Vrishabha": 1, "Kanya": 1, "Makara": 1,   # Vaishya
    "Mithuna": 2, "Tula": 2, "Kumbha": 2,      # Shudra (actually Brahmin for some)
    "Karka": 3, "Vrischika": 3, "Meena": 3,    # Brahmin
}

# Yoni (animal nature) for each nakshatra
YONI = [
    "Horse", "Elephant", "Sheep", "Serpent", "Serpent", "Dog",
    "Cat", "Sheep", "Cat", "Rat", "Rat", "Cow",
    "Buffalo", "Tiger", "Buffalo", "Tiger", "Deer", "Deer",
    "Dog", "Monkey", "Mongoose", "Monkey", "Lion", "Horse",
    "Lion", "Cow", "Elephant",
]

# Gana (temperament) for each nakshatra
GANA = [
    "Deva", "Manushya", "Rakshasa", "Manushya", "Deva", "Manushya",
    "Deva", "Deva", "Rakshasa", "Rakshasa", "Manushya", "Manushya",
    "Deva", "Rakshasa", "Deva", "Rakshasa", "Deva", "Rakshasa",
    "Rakshasa", "Manushya", "Manushya", "Deva", "Rakshasa", "Rakshasa",
    "Manushya", "Manushya", "Deva",
]

# Nadi for each nakshatra (0=Adi, 1=Madhya, 2=Antya)
NADI = [
    0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0,
    0, 1, 2, 2, 1, 0, 0, 1, 2,
]

# ─── Weekday Rulers ───────────────────────────────────────────
WEEKDAY_RULERS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
WEEKDAY_NAMES = {
    "en": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
    "hi": ["रविवार", "सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार"],
}

# ─── Navamsa Mapping ──────────────────────────────────────────
# For each sign, the navamsa starts from a specific sign
# Fire signs (1,5,9) start from Aries, Earth from Cap, Air from Libra, Water from Cancer
NAVAMSA_START = [0, 9, 6, 3, 0, 9, 6, 3, 0, 9, 6, 3]  # 0-indexed sign number
