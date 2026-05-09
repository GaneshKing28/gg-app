# GG — AI Life Companion 🤝
> Your AI companion for Life, Goals & Growth

Built for my major project. Privacy-first, fully local, 100% free stack.

---

## 🏗️ Architecture

13 pipelines as per the system design:

| Pipeline | Description | Status |
|----------|-------------|--------|
| 1 | First Launch & Privacy Consent | ✅ Built |
| 2 | Conversation & Parsing Engine | ✅ Built |
| 3 | Tone & Empathy Engine | ✅ Built |
| 4 | Proactive Trigger Pipeline | 🔄 Week 2 |
| 5 | Task Detection & Category Flow | ✅ Built |
| 6 | Surge Detection & Handling | 🔄 Week 2 |
| 7 | Difficulty Scoring Engine | ✅ Built |
| 8 | Points Calculation Pipeline | ✅ Built |
| 9 | Quest Generator Pipeline | ✅ Built |
| 10 | Score & Tier Calculation Engine | ✅ Built |
| 11 | Local Data Architecture (SQLite) | ✅ Built |
| 12 | Anonymous Data Pipeline | 🔄 Week 3 |
| 13 | Output Layer Pipeline | 🔄 Week 3 |

---

## 🛠️ Tech Stack (100% Free)

- **Backend**: Python + FastAPI
- **Database**: SQLite (on-device, encrypted)
- **AI Engine**: Ollama (local LLM — Llama 3 or Mistral)
- **Frontend**: React Native + Expo (Week 3)
- **Hosting**: Render free tier (for demo)

---

## 🚀 Setup & Run

### 1. Install Ollama (the AI engine)
```bash
# Mac/Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Then pull the model (do this once, ~4GB download)
ollama pull llama3
```

### 2. Start Ollama
```bash
ollama serve
# Runs on http://localhost:11434
```

### 3. Set up the Python backend
```bash
cd gg-app/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Run the backend
```bash
uvicorn app.main:app --reload --port 8000
```

Backend now live at: **http://localhost:8000**
API docs at: **http://localhost:8000/docs** (auto-generated!)

### 5. Generate training datasets
```bash
python generate_datasets.py
# Creates /datasets/ with 115 training examples
```

---

## 📡 API Endpoints

### Users
- `POST /api/users/create` — Create user with consent
- `GET /api/users/{user_id}` — Get user profile

### Conversation (GG Chat)
- `POST /api/conversation/message` — Send message, get GG response

### Tasks
- `POST /api/tasks/create` — Add task (auto difficulty scoring)
- `POST /api/tasks/{id}/complete` — Complete task (auto points)
- `GET /api/tasks/user/{user_id}` — Get all tasks

### Scores
- `GET /api/scores/{user_id}/life-score` — Full score breakdown

### Quests
- `GET /api/quests/{user_id}/daily` — Get today's quest
- `POST /api/quests/{user_id}/complete-quest` — Award quest points

---

## 🧪 Quick Test (after running backend)

```bash
# Create a user
curl -X POST http://localhost:8000/api/users/create \
  -H "Content-Type: application/json" \
  -d '{"name": "Aaryan", "consent_given": true}'

# Send GG a message
curl -X POST http://localhost:8000/api/conversation/message \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "message": "I have 3 assignments due tomorrow and only 2 hours",
    "conversation_history": []
  }'

# Create a task
curl -X POST http://localhost:8000/api/tasks/create \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "title": "Finish dissertation chapter",
    "category": "Academic",
    "priority": 3
  }'
```

---

## 📁 Project Structure

```
gg-app/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── database/
│   │   │   └── db.py                # SQLite setup (Pipeline 11)
│   │   ├── routes/
│   │   │   ├── users.py             # User management
│   │   │   ├── tasks.py             # Task CRUD + completion
│   │   │   ├── scores.py            # Life score (Pipeline 10)
│   │   │   ├── conversation.py      # GG chat (Pipeline 2+3)
│   │   │   └── quests.py            # Daily quests (Pipeline 9)
│   │   └── services/
│   │       ├── tone_engine.py       # Tone + Ollama (Pipeline 3)
│   │       ├── difficulty_engine.py # Difficulty scoring (Pipeline 7)
│   │       └── points_engine.py     # Points + tiers (Pipeline 8+10)
│   ├── generate_datasets.py         # Training data generator
│   └── requirements.txt
├── datasets/
│   ├── tone_detection_dataset.json     # 60 examples
│   ├── task_category_dataset.json      # 50 examples
│   └── gg_conversation_dataset.json    # 5 conversation pairs
└── README.md
```

---

## 🗓️ 4-Week Build Plan

| Week | Focus | Deliverable |
|------|-------|-------------|
| 1 | Backend core + DB + scoring engines | ✅ This week |
| 2 | Ollama AI integration + surge + proactive | Pipelines 4, 6 |
| 3 | React Native frontend — GG chat + dashboard | Mobile UI |
| 4 | Connect everything + polish + demo prep | Final demo |

---

## 🔒 Privacy

- All data stored in SQLite **on the device only**
- No data leaves the device without explicit user consent
- Ollama runs **100% locally** — no messages sent to any server
- Anonymous analytics are opt-in only

---

*Built with Python, FastAPI, SQLite, Ollama (Llama 3), React Native*
