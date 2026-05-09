"""
GG - Points Calculation Pipeline (Pipeline 8)
Formula: Base Points × Difficulty Multiplier × Surge Modifier
"""

from app.services.difficulty_engine import calculate_difficulty, TaskSignals

# Base points by task type (from diagram)
BASE_POINTS = {
    "daily":          (10, 40),    # min, max
    "very_important": (50, 150),
    "quest":          (100, 300),
}

# Difficulty multiplier: score 1-10 → multiplier 0.6x to 2.0x
def get_difficulty_multiplier(difficulty_score: float) -> float:
    """
    Linear scale: difficulty 1 = 0.6x, difficulty 10 = 2.0x
    """
    multiplier = 0.6 + (difficulty_score - 1) * (1.4 / 9)
    return round(multiplier, 2)


def get_surge_modifier(is_surge_day: bool) -> float:
    """Surge days give 1.2x to 1.5x bonus (Pipeline 6)."""
    return 1.35 if is_surge_day else 1.0


def calculate_points(
    task_type: str,
    difficulty_score: float,
    is_surge_day: bool = False,
    base_override: int = None
) -> int:
    """
    Calculate final points awarded for completing a task.

    Args:
        task_type: 'daily', 'very_important', or 'quest'
        difficulty_score: 1.0 to 10.0 from difficulty engine
        is_surge_day: whether Pipeline 6 surge is active
        base_override: optional fixed base points (skips range calculation)

    Returns:
        Final integer points to award
    """
    if base_override:
        base = base_override
    else:
        min_pts, max_pts = BASE_POINTS.get(task_type, (10, 40))
        # Scale base within range by difficulty
        base = int(min_pts + (difficulty_score / 10) * (max_pts - min_pts))

    diff_mult  = get_difficulty_multiplier(difficulty_score)
    surge_mult = get_surge_modifier(is_surge_day)

    final = int(base * diff_mult * surge_mult)
    return final


def calculate_life_score(module_scores: dict, streak_multiplier: float) -> float:
    """
    Life Score = (Sum of Module Scores × Module Weights) × Streak Multiplier
    Pipeline 10 — 7 modules.
    """
    module_weights = {
        "tasks":    0.25,
        "mood":     0.15,
        "spending": 0.15,
        "goals":    0.15,
        "habits":   0.15,
        "time":     0.10,
        "personal": 0.05,
    }

    weighted_sum = sum(
        module_scores.get(module, 0) * weight
        for module, weight in module_weights.items()
    )

    life_score = weighted_sum * streak_multiplier
    return round(life_score, 1)


def get_tier(life_score: float) -> str:
    """Assign tier based on life score (Pipeline 10)."""
    if life_score < 1500:
        return "Iron"
    elif life_score < 3000:
        return "Bronze"
    elif life_score < 5000:
        return "Silver"
    elif life_score < 8000:
        return "Gold"
    else:
        return "Platinum"


def get_streak_multiplier(streak_days: int) -> float:
    """
    Streak multiplier grows with consistency.
    0 days = 1.0x, 7 days = 1.1x, 30 days = 1.25x, 100 days = 1.5x
    """
    if streak_days == 0:
        return 1.0
    elif streak_days < 7:
        return round(1.0 + streak_days * 0.01, 2)
    elif streak_days < 30:
        return round(1.07 + (streak_days - 7) * 0.008, 2)
    elif streak_days < 100:
        return round(1.25 + (streak_days - 30) * 0.003, 2)
    else:
        return 1.5  # cap at 1.5x
