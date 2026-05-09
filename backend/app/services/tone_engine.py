"""
GG - Tone & Empathy Engine (Pipeline 3)
Uses Ollama (free, local) to run Llama 3 or Mistral.
Detects mood, classifies tone, injects context, generates empathetic response.
100% on-device. No API costs.
"""

import httpx
import json
from typing import Optional

# Ollama runs locally on port 11434
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3"  # can also use "mistral" — run: ollama pull llama3


# Tone states GG can detect (from Pipeline 3 diagram)
TONE_STATES = [
    "stressed", "overwhelmed", "rushed", "tired",
    "low_energy", "motivated", "neutral"
]

# Signal keywords for quick pre-LLM detection (faster + fallback)
SIGNAL_KEYWORDS = {
    "stressed":     ["stressed", "stress", "pressure", "tense"],
    "overwhelmed":  ["overwhelmed", "too much", "can't cope", "drowning", "loads"],
    "rushed":       ["rushed", "no time", "only have", "hurry", "quick"],
    "tired":        ["tired", "exhausted", "drained", "no energy", "sleepy"],
    "low_energy":   ["low energy", "sluggish", "unmotivated", "can't be bothered"],
    "motivated":    ["motivated", "ready", "let's go", "excited", "pumped"],
}


def quick_tone_detect(message: str) -> Optional[str]:
    """
    Fast keyword-based tone detection before calling Ollama.
    Returns tone label or None if unclear.
    """
    message_lower = message.lower()
    for tone, keywords in SIGNAL_KEYWORDS.items():
        if any(kw in message_lower for kw in keywords):
            return tone
    return None


async def parse_message_signals(user_message: str, conversation_history: list) -> dict:
    """
    Pipeline 2 + 3: Parse user message for all signals using Ollama.
    Returns structured signals dict.
    """
    system_prompt = """You are a signal extraction engine for GG, an AI life companion.
    
Extract the following from the user's message and return ONLY valid JSON, nothing else:
{
  "tone": "one of: stressed, overwhelmed, rushed, tired, low_energy, motivated, neutral",
  "tasks_mentioned": ["list of tasks the user mentioned"],
  "mood_score": 5,  // 1-10, where 1=very negative, 10=very positive
  "has_time_constraint": true/false,
  "time_available_minutes": null,  // or integer if mentioned
  "spending_mentioned": false,
  "goals_mentioned": [],
  "needs_help_prioritising": true/false,
  "emotional_support_needed": true/false
}"""

    # Build conversation context
    messages_text = "\n".join([
        f"{m['role'].upper()}: {m['content']}"
        for m in conversation_history[-6:]  # last 3 exchanges
    ])
    messages_text += f"\nUSER: {user_message}"

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(OLLAMA_URL, json={
                "model": OLLAMA_MODEL,
                "prompt": f"{system_prompt}\n\nConversation:\n{messages_text}",
                "stream": False,
            })
            result = response.json()
            raw_text = result.get("response", "{}")

            # Clean and parse JSON
            raw_text = raw_text.strip()
            if "```" in raw_text:
                raw_text = raw_text.split("```")[1].replace("json", "").strip()

            signals = json.loads(raw_text)
            return signals

    except Exception as e:
        # Fallback to keyword detection if Ollama unavailable
        tone = quick_tone_detect(user_message) or "neutral"
        return {
            "tone": tone,
            "tasks_mentioned": [],
            "mood_score": 5,
            "has_time_constraint": False,
            "time_available_minutes": None,
            "spending_mentioned": False,
            "goals_mentioned": [],
            "needs_help_prioritising": False,
            "emotional_support_needed": tone in ["stressed", "overwhelmed", "tired"]
        }


async def generate_gg_response(
    user_message: str,
    signals: dict,
    conversation_history: list,
    user_name: str = "there",
    streak_days: int = 0,
    tier: str = "Iron"
) -> str:
    """
    Pipeline 3 final step: Generate GG's empathetic, context-aware response.
    Tone is adjusted based on detected signals.
    """
    tone = signals.get("tone", "neutral")

    # Tone-specific instructions for GG
    tone_instructions = {
        "stressed": "Be calm, reassuring, and reduce overwhelm. Break things down small.",
        "overwhelmed": "Be extremely gentle. Acknowledge the feeling first. Offer to help prioritise.",
        "rushed": "Be quick and efficient. Short sentences. Get straight to the point.",
        "tired": "Be soft and low-pressure. Offer easy wins. Don't add to the pile.",
        "low_energy": "Be encouraging but realistic. Celebrate small steps.",
        "motivated": "Match their energy! Be enthusiastic and ambitious.",
        "neutral": "Be warm, friendly, and helpful.",
    }

    context_block = f"""
User name: {user_name}
Current streak: {streak_days} days
Tier: {tier}
Detected tone: {tone}
Tasks mentioned: {signals.get('tasks_mentioned', [])}
Time available: {signals.get('time_available_minutes', 'not specified')} minutes
Needs prioritisation help: {signals.get('needs_help_prioritising', False)}
Emotional support needed: {signals.get('emotional_support_needed', False)}
"""

    system_prompt = f"""You are GG 👋, a warm, emotionally intelligent AI life companion.
Your personality: caring, direct, non-judgmental, slightly casual but always supportive.
You help users with tasks, habits, goals, mood, spending and personal growth.

Tone instruction: {tone_instructions.get(tone, tone_instructions['neutral'])}

User context:
{context_block}

Rules:
- Keep response under 3 sentences unless explaining a plan
- Use emojis sparingly but naturally (1-2 max)
- Never be preachy or lecture the user
- If tasks were mentioned, acknowledge them
- If emotional support is needed, validate FIRST before problem-solving
- Sign off as GG naturally
"""

    history_text = "\n".join([
        f"{m['role'].upper()}: {m['content']}"
        for m in conversation_history[-6:]
    ])
    full_prompt = f"{system_prompt}\n\nConversation:\n{history_text}\nUSER: {user_message}\nGG:"

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(OLLAMA_URL, json={
                "model": OLLAMA_MODEL,
                "prompt": full_prompt,
                "stream": False,
            })
            result = response.json()
            return result.get("response", "Hey! I'm here. Tell me more 😊").strip()

    except Exception:
        # Fallback responses when Ollama isn't running
        fallbacks = {
            "stressed": "Hey, breathe — you've got this. Let's figure out what actually needs doing right now. 💪",
            "overwhelmed": "That sounds like a lot. Let's break it down together, one thing at a time 🤝",
            "rushed": "Got it, let's be quick — what's the most urgent thing?",
            "tired": "No pressure at all. Even just one small thing counts today 🙏",
            "motivated": "Love the energy! Let's make it count — what are we smashing today? 🚀",
            "neutral": "Hey! I'm here to help. What's on your plate today?",
        }
        return fallbacks.get(tone, fallbacks["neutral"])
