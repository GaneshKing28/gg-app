"""GG - Scores Route (Pipeline 10)"""
from fastapi import APIRouter
from app.database.db import get_connection
from app.services.points_engine import calculate_life_score, get_tier, get_streak_multiplier

router = APIRouter()

@router.get("/{user_id}/life-score")
def get_life_score(user_id: int):
    conn = get_connection()
    tasks = conn.execute(
        "SELECT SUM(points) as total FROM tasks WHERE user_id = ? AND status = 'completed'",
        (user_id,)
    ).fetchone()
    streak_row = conn.execute(
        "SELECT current_streak, best_streak FROM streaks WHERE user_id = ?", (user_id,)
    ).fetchone()
    conn.close()

    task_points = tasks["total"] or 0
    streak_days = streak_row["current_streak"] if streak_row else 0
    best_streak = streak_row["best_streak"] if streak_row else 0
    streak_mult = get_streak_multiplier(streak_days)

    module_scores = {"tasks": task_points, "mood": 0, "spending": 0,
                     "goals": 0, "habits": 0, "time": 0, "personal": 0}
    life_score = calculate_life_score(module_scores, streak_mult)
    tier = get_tier(life_score)

    return {
        "user_id": user_id,
        "life_score": life_score,
        "tier": tier,
        "task_points": task_points,
        "streak_days": streak_days,
        "best_streak": best_streak,
        "streak_multiplier": streak_mult,
        "module_scores": module_scores
    }
