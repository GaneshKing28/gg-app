"""
GG - AI Life Companion
FastAPI Backend Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.db import init_db
from app.routes import users, tasks, scores, conversation, quests

app = FastAPI(
    title="GG API",
    description="Backend for GG - Your AI companion for Life, Goals & Growth",
    version="1.0.0"
)

# Allow React Native frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all route modules
app.include_router(users.router,        prefix="/api/users",        tags=["Users"])
app.include_router(tasks.router,        prefix="/api/tasks",        tags=["Tasks"])
app.include_router(scores.router,       prefix="/api/scores",       tags=["Scores"])
app.include_router(conversation.router, prefix="/api/conversation",  tags=["Conversation"])
app.include_router(quests.router,       prefix="/api/quests",       tags=["Quests"])

@app.on_event("startup")
async def startup():
    """Initialise the SQLite database on first run."""
    init_db()

@app.get("/")
def root():
    return {"message": "GG is live 👋", "status": "ok"}
