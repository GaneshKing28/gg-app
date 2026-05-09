"""
GG - Difficulty Scoring Engine (Pipeline 7)
Calculates task difficulty/effort score from 1-10
based on: time, complexity, mental effort, emotional weight,
physical effort, uncertainty, dependencies
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class TaskSignals:
    estimated_minutes: int       # How long it'll take
    complexity: int              # 1-5 (simple to very complex)
    mental_effort: int           # 1-5
    emotional_weight: int        # 1-5 (e.g. calling a doctor = high)
    physical_effort: int         # 1-5
    uncertainty: int             # 1-5 (how unknown is the outcome)
    dependencies: int            # Number of things blocking this task
    is_overdue: bool = False
    is_surge_day: bool = False   # Pipeline 6 flag


def calculate_difficulty(signals: TaskSignals) -> float:
    """
    Returns a difficulty score from 1.0 (very easy) to 10.0 (very hard).
    Weighted formula based on the GG Difficulty Scoring Engine.
    """

    # Normalise estimated time: 0-30min = 1, 30-60 = 2, 60-120 = 3, 120-240 = 4, 240+ = 5
    if signals.estimated_minutes <= 30:
        time_score = 1
    elif signals.estimated_minutes <= 60:
        time_score = 2
    elif signals.estimated_minutes <= 120:
        time_score = 3
    elif signals.estimated_minutes <= 240:
        time_score = 4
    else:
        time_score = 5

    # Weighted average of all signals (weights add to 1.0)
    raw_score = (
        time_score           * 0.20 +
        signals.complexity   * 0.20 +
        signals.mental_effort * 0.20 +
        signals.emotional_weight * 0.15 +
        signals.physical_effort  * 0.10 +
        signals.uncertainty      * 0.10 +
        min(signals.dependencies, 5) * 0.05
    )

    # Scale from 1-5 range to 1-10 range
    difficulty = ((raw_score - 1) / 4) * 9 + 1

    # Boost for overdue or surge day
    if signals.is_overdue:
        difficulty = min(difficulty + 1.0, 10.0)
    if signals.is_surge_day:
        difficulty = min(difficulty + 0.5, 10.0)

    return round(difficulty, 1)


def get_difficulty_label(score: float) -> str:
    """Convert numeric score to display label."""
    if score <= 2.0:
        return "Very Easy"
    elif score <= 4.0:
        return "Easy"
    elif score <= 6.0:
        return "Medium"
    elif score <= 8.0:
        return "Hard"
    else:
        return "Very Hard"


def quick_difficulty(category: str, title: str = "") -> float:
    """
    Fast difficulty estimate when we only have category + title.
    Used during conversation parsing before user gives full details.
    """
    category_defaults = {
        "Academic":  TaskSignals(90, 3, 4, 2, 1, 3, 1),
        "Work":      TaskSignals(60, 3, 3, 2, 1, 2, 2),
        "Personal":  TaskSignals(30, 2, 2, 2, 2, 2, 0),
        "Health":    TaskSignals(45, 2, 2, 4, 3, 2, 0),
        "Finance":   TaskSignals(45, 3, 3, 3, 1, 3, 1),
        "Other":     TaskSignals(30, 2, 2, 1, 1, 2, 0),
    }
    signals = category_defaults.get(category, category_defaults["Other"])
    return calculate_difficulty(signals)
