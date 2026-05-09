"""
GG - Tasks API Route
Handles task creation, completion, categorisation (Pipeline 5)
Integrates difficulty engine (Pipeline 7) and points engine (Pipeline 8)
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.database.db import get_connection
from app.services.difficulty_engine import quick_difficulty, get_difficulty_label
from app.services.points_engine import calculate_points, get_streak_multiplier

router = APIRouter()


class TaskCreate(BaseModel):
    user_id: int
    title: str
    description: Optional[str] = None
    category: str = "Other"          # Academic, Work, Personal, Health, Finance, Other
    due_date: Optional[str] = None
    priority: int = 1                # 1=normal, 2=important, 3=very important
    estimated_minutes: Optional[int] = None


class TaskComplete(BaseModel):
    is_surge_day: bool = False


@router.post("/create")
def create_task(task: TaskCreate):
    """
    Create a new task with auto-calculated difficulty score.
    Pipeline 5 (task detection) feeds into this.
    """
    difficulty = quick_difficulty(task.category, task.title)
    label = get_difficulty_label(difficulty)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO tasks (user_id, title, description, category, due_date, priority, difficulty_score)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        task.user_id, task.title, task.description,
        task.category, task.due_date, task.priority, difficulty
    ))
    task_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {
        "task_id": task_id,
        "title": task.title,
        "category": task.category,
        "difficulty_score": difficulty,
        "difficulty_label": label,
        "message": f"Task saved! Difficulty: {label} ({difficulty}/10) 💪"
    }


@router.post("/{task_id}/complete")
def complete_task(task_id: int, body: TaskComplete):
    """
    Mark a task as complete and award points.
    Pipeline 8: points = base × difficulty × surge modifier.
    """
    conn = get_connection()
    task = conn.execute(
        "SELECT * FROM tasks WHERE task_id = ?", (task_id,)
    ).fetchone()

    if not task:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    if task["status"] == "completed":
        conn.close()
        return {"message": "Already completed!", "points_earned": task["points"]}

    # Get streak for multiplier
    streak_row = conn.execute(
        "SELECT current_streak FROM streaks WHERE user_id = ?", (task["user_id"],)
    ).fetchone()
    streak_days = streak_row["current_streak"] if streak_row else 0

    # Determine task type for base points
    priority_map = {1: "daily", 2: "daily", 3: "very_important"}
    task_type = priority_map.get(task["priority"], "daily")

    points = calculate_points(
        task_type=task_type,
        difficulty_score=task["difficulty_score"],
        is_surge_day=body.is_surge_day
    )

    # Save points and mark complete
    conn.execute("""
        UPDATE tasks SET status = 'completed', points = ?, updated_at = datetime('now')
        WHERE task_id = ?
    """, (points, task_id))

    # Update streak
    today = datetime.now().strftime("%Y-%m-%d")
    if streak_row:
        new_streak = streak_days + 1
        conn.execute("""
            UPDATE streaks SET current_streak = ?,
            best_streak = MAX(best_streak, ?), last_active_date = ?
            WHERE user_id = ?
        """, (new_streak, new_streak, today, task["user_id"]))
    else:
        conn.execute("""
            INSERT INTO streaks (user_id, current_streak, best_streak, last_active_date)
            VALUES (?, 1, 1, ?)
        """, (task["user_id"], today))

    conn.commit()
    conn.close()

    return {
        "task_id": task_id,
        "status": "completed",
        "points_earned": points,
        "streak_days": streak_days + 1,
        "surge_bonus": body.is_surge_day,
        "message": f"🎉 Task complete! You earned {points} points!"
    }


@router.get("/user/{user_id}")
def get_user_tasks(user_id: int, status: Optional[str] = None):
    """Get all tasks for a user, optionally filtered by status."""
    conn = get_connection()
    if status:
        tasks = conn.execute(
            "SELECT * FROM tasks WHERE user_id = ? AND status = ? ORDER BY due_date ASC",
            (user_id, status)
        ).fetchall()
    else:
        tasks = conn.execute(
            "SELECT * FROM tasks WHERE user_id = ? ORDER BY due_date ASC",
            (user_id,)
        ).fetchall()
    conn.close()
    return [dict(t) for t in tasks]


@router.delete("/{task_id}")
def delete_task(task_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM tasks WHERE task_id = ?", (task_id,))
    conn.commit()
    conn.close()
    return {"message": "Task deleted"}
