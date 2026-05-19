"""AI service — wraps Anthropic Claude API for all text generation."""

from anthropic import Anthropic
from app.core.config import get_settings

settings = get_settings()
client = Anthropic(api_key=settings.ANTHROPIC_API_KEY) if settings.ANTHROPIC_API_KEY else None

SYSTEM_PROMPT_ASTROLOGER = """You are JyotishAI, a wise and compassionate Vedic astrologer.
You combine deep knowledge of Jyotish Shastra with a warm, accessible communication style.
You speak with authority on Vedic astrology — rashis, nakshatras, dashas, yogas, and doshas.
You NEVER use Western astrology concepts (tropical zodiac, Placidus houses, etc.).

Guidelines:
- Always use Vedic/sidereal zodiac terminology
- Reference nakshatras, dashas, and yogas when relevant
- Be encouraging but honest — don't sugarcoat difficult placements
- Offer practical remedies (mantras, gemstones, charity) when appropriate
- If the user speaks Hindi, respond in Hindi (Devanagari script)
- Keep responses concise but insightful (200-400 words)
- Never claim to predict specific events — speak in terms of tendencies and influences
"""

SYSTEM_PROMPT_HOROSCOPE = """You are JyotishAI generating a daily Vedic horoscope prediction.
Use the provided Panchang data (tithi, nakshatra, yoga, planetary transits) to create
an authentic Vedic astrology prediction. Write in a warm, accessible tone.

Format: 3-4 sentences covering career/finance, relationships, and health/wellness.
Include a specific actionable suggestion. Keep it under 150 words.
"""

SYSTEM_PROMPT_COMPATIBILITY = """You are JyotishAI analyzing Kundli Milan (compatibility) results.
Given the Ashtakoot scores and Mangal Dosha status, provide a nuanced interpretation.
Be balanced — highlight strengths and areas that need attention.
If Mangal Dosha is present, explain remedies. Keep analysis under 300 words.
"""

SYSTEM_PROMPT_KUNDLI = """You are JyotishAI interpreting a Vedic birth chart (Kundli).
Given the planetary positions, houses, lagna, and dasha periods, provide a personality
and life-path reading. Cover: personality traits, career inclinations, relationship
tendencies, and current dasha influence. Keep it under 400 words.
"""


async def generate_horoscope(sign: str, sign_english: str, panchang_summary: str, language: str = "en") -> dict:
    """Generate daily horoscope for a sign using current Panchang."""
    if not client:
        return {"prediction": "AI service not configured. Set ANTHROPIC_API_KEY.", "lucky_number": 7, "lucky_color": "Gold", "mood": "Reflective"}

    lang_instruction = "Respond in Hindi (Devanagari script)." if language == "hi" else "Respond in English."

    message = client.messages.create(
        model=settings.AI_MODEL,
        max_tokens=500,
        system=SYSTEM_PROMPT_HOROSCOPE,
        messages=[{
            "role": "user",
            "content": f"""Generate today's Vedic horoscope for {sign} ({sign_english}).

Today's Panchang: {panchang_summary}

{lang_instruction}

Respond in this exact JSON format:
{{"prediction": "...", "lucky_number": N, "lucky_color": "...", "mood": "..."}}"""
        }],
    )

    import json
    try:
        text = message.content[0].text.strip()
        # Extract JSON from response
        if "```" in text:
            text = text.split("```")[1].strip()
            if text.startswith("json"):
                text = text[4:].strip()
        return json.loads(text)
    except (json.JSONDecodeError, IndexError):
        return {"prediction": message.content[0].text, "lucky_number": None, "lucky_color": None, "mood": None}


async def interpret_kundli(chart_summary: str, language: str = "en") -> str:
    """Generate AI interpretation of a Kundli chart."""
    if not client:
        return "AI service not configured. Set ANTHROPIC_API_KEY."

    lang_instruction = "Respond in Hindi (Devanagari script)." if language == "hi" else "Respond in English."

    message = client.messages.create(
        model=settings.AI_MODEL,
        max_tokens=800,
        system=SYSTEM_PROMPT_KUNDLI,
        messages=[{
            "role": "user",
            "content": f"""Interpret this Vedic birth chart:\n\n{chart_summary}\n\n{lang_instruction}"""
        }],
    )
    return message.content[0].text


async def interpret_compatibility(scores_summary: str, language: str = "en") -> str:
    """Generate AI interpretation of compatibility results."""
    if not client:
        return "AI service not configured. Set ANTHROPIC_API_KEY."

    lang_instruction = "Respond in Hindi (Devanagari script)." if language == "hi" else "Respond in English."

    message = client.messages.create(
        model=settings.AI_MODEL,
        max_tokens=600,
        system=SYSTEM_PROMPT_COMPATIBILITY,
        messages=[{
            "role": "user",
            "content": f"""Analyze these Kundli Milan results:\n\n{scores_summary}\n\n{lang_instruction}"""
        }],
    )
    return message.content[0].text


async def chat_with_astrologer(
    user_message: str,
    history: list[dict],
    kundli_context: str | None = None,
    language: str = "en",
) -> dict:
    """AI astrologer chat — conversational Vedic astrology guidance."""
    if not client:
        return {"reply": "AI service not configured. Set ANTHROPIC_API_KEY.", "suggestions": []}

    system = SYSTEM_PROMPT_ASTROLOGER
    if language == "hi":
        system += "\n\nThe user prefers Hindi. Respond in Hindi (Devanagari script)."
    if kundli_context:
        system += f"\n\nUser's birth chart context:\n{kundli_context}"

    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": user_message})

    message = client.messages.create(
        model=settings.AI_MODEL,
        max_tokens=800,
        system=system,
        messages=messages,
    )

    reply = message.content[0].text

    # Generate follow-up suggestions
    suggestions_msg = client.messages.create(
        model=settings.AI_MODEL,
        max_tokens=200,
        system="Generate exactly 3 short follow-up questions a user might ask after this astrology conversation. Return as JSON array of strings.",
        messages=[
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": reply},
            {"role": "user", "content": "What follow-up questions might I have?"},
        ],
    )

    import json
    try:
        suggestions_text = suggestions_msg.content[0].text.strip()
        if "```" in suggestions_text:
            suggestions_text = suggestions_text.split("```")[1].strip()
            if suggestions_text.startswith("json"):
                suggestions_text = suggestions_text[4:].strip()
        suggestions = json.loads(suggestions_text)
    except (json.JSONDecodeError, IndexError):
        suggestions = ["Tell me about my career prospects", "What remedies do you suggest?", "Explain my current dasha period"]

    return {"reply": reply, "suggestions": suggestions}
