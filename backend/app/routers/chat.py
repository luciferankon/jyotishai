"""AI Astrologer Chat API — conversational Vedic astrology guidance."""

from fastapi import APIRouter, HTTPException

from app.schemas.astrology import ChatRequest, ChatResponse
from app.services import ai_service

router = APIRouter()


@router.post("/ask", response_model=ChatResponse)
async def chat_with_astrologer(req: ChatRequest):
    """Chat with the AI Vedic astrologer."""
    # Build history
    history = [{"role": m.role, "content": m.content} for m in req.history]

    # Optional: load kundli context if kundli_id is provided
    kundli_context = None
    # TODO: fetch from database when kundli_id is provided

    try:
        result = await ai_service.chat_with_astrologer(
            user_message=req.message,
            history=history,
            kundli_context=kundli_context,
            language=req.language,
        )
    except Exception as e:
        raise HTTPException(500, f"AI service error: {str(e)}")

    return ChatResponse(
        reply=result["reply"],
        suggestions=result.get("suggestions", []),
    )
