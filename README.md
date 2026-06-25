# 🚀 OMNIA AI Platform

A next-generation AI Employee + Personal Assistant platform with voice interaction, autonomous task execution, multi-agent collaboration, and workspace management.

## ✨ Features

- 🤖 **Multi-Agent System** - Supervisor, Planner, Memory, Execution, Email, Calendar, CRM, Browser Automation, Research, Coding, QA, DevOps, Marketing, Support Agents
- 🎙️ **Voice Assistant** - Push-to-talk, wake word detection ("Hey Omnia"), real-time streaming, interrupt capability
- 💬 **Chat Interface** - Message AI agents directly, mention agents (@FrontendAgent), threaded discussions
- 📊 **Dashboard** - Unified Command Center with analytics, active tasks, meetings, notifications
- 🐛 **AI Bug Tracking** - Built-in Jira-like bug tracking system
- 🧠 **Memory System** - Short-term, long-term, semantic, episodic, task, and workspace memory
- 🌐 **Browser Automation** - Auto-login, form filling, file upload/download, multi-step workflows
- 📧 **Email & Calendar** - AI-managed email and scheduling
- 📈 **Analytics** - Real-time agent activity and workspace analytics
- 🏢 **CRM** - Customer relationship management with AI insights
- 📄 **Documents** - AI-powered document management and knowledge base

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14 + TailwindCSS + shadcn/ui |
| Backend | FastAPI + Python 3.11 |
| Database | PostgreSQL 15 |
| Cache | Redis 7 |
| Vector DB | Qdrant |
| Task Queue | Celery + Redis |
| AI Model | Google Gemini API (Free Tier) |
| Speech-to-Text | Browser Web Speech API (Free) |
| Text-to-Speech | Browser Web Speech API (Free) |
| Browser Auto | Playwright |

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for local frontend dev)
- Python 3.11+ (for local backend dev)

### Option 1: Docker Compose (Recommended)

```bash
# 1. Clone and navigate
cd omnia-ai-platform

# 2. Copy environment file
cp .env.example .env

# 3. Add your Gemini API key to .env
# GEMINI_API_KEY=your_actual_key_here

# 4. Start all services
docker-compose up -d

# 5. Access the app
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000/docs
# Qdrant: http://localhost:6333/dashboard
```

### Option 2: Manual Setup

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set up database (make sure PostgreSQL is running)
alembic upgrade head

# Start backend
uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 📁 Project Structure

```
omnia-ai-platform/
├── frontend/           # Next.js 14 application
│   ├── app/           # App router pages
│   ├── components/    # React components
│   ├── lib/          # Utilities & hooks
│   └── public/       # Static assets
├── backend/           # FastAPI application
│   ├── app/
│   │   ├── api/      # API endpoints
│   │   ├── core/     # Config & security
│   │   ├── models/   # Database models
│   │   ├── schemas/  # Pydantic schemas
│   │   ├── services/ # Business logic
│   │   ├── agents/   # AI agents
│   │   └── tasks/    # Celery tasks
│   └── tests/
├── docker/           # Docker configurations
└── scripts/          # Helper scripts
```

## 🔑 Getting API Keys (All Free Tier)

### Google Gemini API
1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the key to your `.env` file

### Qdrant (Self-hosted - Free)
- Already included in docker-compose, no key needed!
- Or use [Qdrant Cloud](https://cloud.qdrant.io/) free tier

## 📝 API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📄 License

MIT License - feel free to use for personal and commercial projects.

---

Built with ❤️ for the AI-powered future.
