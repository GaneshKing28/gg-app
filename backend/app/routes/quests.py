"""GG - Quests Route (Pipeline 9) — Daily challenges based on weakest module."""
from fastapi import APIRouter
from app.database.db import get_connection

router = APIRouter()

QUEST_TEMPLATES = {
    "tasks": [
        {"title": "Task Terminator", "description": "Complete 3 tasks on time today", "points_reward": 150},
        {"title": "No Procrastination", "description": "Start your top priority task within 1 hour", "points_reward": 100},
    ],
    "mood": [
        {"title": "Mood Booster", "description": "Log your mood 3 times today", "points_reward": 75},
        {"title": "Positive Streak", "description": "End the day with a mood score above 6", "points_reward": 100},
    ],
    "habits": [
        {"title": "Habit Hero", "description": "Complete all your habits today", "points_reward": 125},
    ],
}

@router.get("/{user_id}/daily")
def get_daily_quest(user_id: int):
    """Generate a daily quest. In full build: based on weakest module score."""
    import random
    from datetime import datetime

    # Simple version: random quest from tasks module
    # Full version: detect weakest module score and target that
    module = "tasks"
    quest = random.choice(QUEST_TEMPLATES[module])

    return {
        "user_id": user_id,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "module_targeted": module,
        **quest,
        "message": f"Your quest today: {quest['title']} 🎯 Complete it for {quest['points_reward']} points!"
    }

@router.post("/{user_id}/complete-quest")
def complete_quest(user_id: int, quest_title: str, points_reward: int):
    """Award quest completion points."""
    conn = get_connection()
    conn.execute("""
        INSERT INTO quests (user_id, title, points_reward, status)
        VALUES (?, ?, ?, 'completed')
    """, (user_id, quest_title, points_reward))
    conn.commit()
    conn.close()
    return {"message": f"Quest complete! +{points_reward} points 🏆", "points_awarded": points_reward}
