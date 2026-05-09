"""
GG - Conversation API Route (Pipeline 2 + 3)
POST /api/conversation/message  → GG responds
GET  /api/conversation/history  → fetch chat history
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.services.tone_engine import parse_message_signals, generate_gg_response
from app.database.db import get_connection

router = APIRouter()


class MessageRequest(BaseModel):
    user_id: int
    message: str
    conversation_history: List[dict] = []  # [{"role": "user"/"assistant", "content": "..."}]


class MessageResponse(BaseModel):
    reply: str
    signals: dict
    points_earned: int = 0


@router.post("/message", response_model=MessageResponse)
async def send_message(req: MessageRequest):
    """
    Main GG conversation endpoint.
    Parses signals, generates empathetic response.
    """
    # Get user info
    conn = get_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE user_id = ?", (req.user_id,)
    ).fetchone()

    if not user:
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")

    # Get streak info
    streak_row = conn.execute(
        "SELECT current_streak FROM streaks WHERE user_id = ?", (req.user_id,)
    ).fetchone()
    streak_days = streak_row["current_streak"] if streak_row else 0

    # Get tier
    score_row = conn.execute(
        "SELECT tier FROM scores WHERE user_id = ? ORDER BY timestamp DESC LIMIT 1",
        (req.user_id,)
    ).fetchone()
    tier = score_row["tier"] if score_row else "Iron"
    conn.close()

    # Pipeline 2: Parse signals from message
    signals = await parse_message_signals(req.message, req.conversation_history)

    # Pipeline 3: Generate GG's response
    reply = await generate_gg_response(
        user_message=req.message,
        signals=signals,
        conversation_history=req.conversation_history,
        user_name=user["name"] or "there",
        streak_days=streak_days,
        tier=tier
    )

    return MessageResponse(
        reply=reply,
        signals=signals,
        points_earned=0  # points awarded separately when tasks completed
    )


@router.get("/signals/{user_id}")
def get_latest_signals(user_id: int):
    """Return the most recently detected signals for a user (for dashboard display)."""
    # In a full build this would read from a signals cache table
    return {
        "user_id": user_id,
        "message": "Signal history coming in v2"
    }
