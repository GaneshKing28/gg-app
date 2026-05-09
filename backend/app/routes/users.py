"""
GG - Users Route
Handles user creation, onboarding, profile.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.database.db import get_connection

router = APIRouter()

class UserCreate(BaseModel):
    name: Optional[str] = None
    consent_given: bool = False

@router.post("/create")
def create_user(user: UserCreate):
    if not user.consent_given:
        raise HTTPException(status_code=400, detail="Consent required to use GG")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (name, consent_flags) VALUES (?, ?)",
        (user.name, '{"analytics": false}')
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return {"user_id": user_id, "name": user.name, "message": "Welcome to GG! 🎉"}

@router.get("/{user_id}")
def get_user(user_id: int):
    conn = get_connection()
    user = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return dict(user)
