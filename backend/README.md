# AI SaaS Platform — Backend

Production-ready FastAPI backend with multi-provider AI, JWT auth, streaming chat, voice I/O, and full CRUD.

---

## 🗂 Project Structure

```
backend/
├── app/
│   ├── main.py                  ← FastAPI app factory + lifespan
│   ├── config.py                ← Pydantic Settings (reads .env)
│   ├── database.py              ← Async SQLAlchemy engine + session
│   ├── dependencies.py          ← FastAPI auth dependencies
│   ├── seed.py                  ← First-run admin + settings seed
│   ├── models/                  ← SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── token.py             ← refresh / reset / verify tokens
│   │   ├── ai_provider.py       ← encrypted API key storage
│   │   ├── conversation.py      ← chat conversations + messages
│   │   ├── notification.py
│   │   ├── audit_log.py
│   │   └── file.py              ← uploaded files + user/system settings
│   ├── schemas/                 ← Pydantic request/response models
│   ├── repositories/            ← DB query layer (no business logic)
│   ├── services/                ← Business logic layer
│   │   ├── auth_service.py
│   │   ├── ai_service.py        ← chat, stream, STT, TTS
│   │   └── __init__.py          ← Dashboard/User/File/Notification services
│   ├── routers/                 ← FastAPI route handlers
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── ai.py                ← providers, conversations, chat, voice
│   │   ├── dashboard.py
│   │   ├── notifications.py
│   │   ├── files.py
│   │   └── settings.py
│   ├── core/
│   │   ├── security.py          ← JWT, bcrypt, Fernet encryption
│   │   ├── exceptions.py        ← typed errors + FastAPI handlers
│   │   ├── logging_config.py    ← loguru setup
│   │   └── middleware.py        ← request-id, access log, security headers
│   └── utils/
│       └── ai_providers/        ← provider adapters + auto-detect registry
│           ├── registry.py      ← key → provider auto-detection
│           ├── anthropic_provider.py
│           ├── openai_provider.py
│           └── other_providers.py  ← Groq, Gemini, Mistral, Cohere, Together, Perplexity
├── tests/
├── uploads/
├── logs/
├── .env.example
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

---

## ⚡ Quick Start

### 1 — Copy environment file
```bash
cp .env.example .env
# Edit .env and set SECRET_KEY and JWT_SECRET_KEY at minimum
```

### 2 — Install dependencies
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3 — Run
```bash
uvicorn app.main:app --reload --port 8000
```

Open **http://localhost:8000/docs** for interactive API documentation.

Default admin account is created automatically:
- Email: `admin@example.com`
- Password: `ChangeMe123!`
*(change these in `.env` before production)*

---

## 🔑 AI Provider Setup — Paste Any Key

The backend **auto-detects** the AI provider from the API key format.  
No manual configuration needed — just paste the key:

| Key prefix | Provider | Free tier |
|------------|----------|-----------|
| `sk-ant-…` | Anthropic Claude | claude-3-haiku |
| `sk-…` | OpenAI GPT | gpt-4o-mini |
| `AIza…` | Google Gemini | gemini-1.5-flash |
| `gsk_…` | Groq (ultra-fast) | llama-3.1-70b |
| `hf_…` | Hugging Face | many models |
| 40-char alphanum | Cohere | command-r |
| 32-char hex | Mistral AI | mistral-small |
| `pplx-…` | Perplexity AI | sonar-small |

### Via API
```bash
curl -X POST http://localhost:8000/api/v1/ai/providers \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"api_key": "sk-ant-api03-...", "is_default": true}'
```

### Via .env (global fallback)
```env
ANTHROPIC_API_KEY=sk-ant-api03-...
OPENAI_API_KEY=sk-...
GROQ_API_KEY=gsk_...
```

---

## 📡 API Endpoints

All routes are prefixed with `/api/v1`.

### Auth
| Method | Path | Description |
|--------|------|-------------|
| POST | `/auth/register` | Register new user |
| POST | `/auth/login` | Login → access + refresh token |
| POST | `/auth/refresh` | Rotate tokens |
| POST | `/auth/logout` | Revoke refresh token |
| POST | `/auth/logout-all` | Revoke all sessions |
| GET  | `/auth/me` | Current user profile |
| POST | `/auth/forgot-password` | Send reset email |
| POST | `/auth/reset-password` | Reset with token |
| POST | `/auth/change-password` | Change password |
| POST | `/auth/verify-email` | Verify email address |

### Users
| Method | Path | Description |
|--------|------|-------------|
| GET  | `/users/me` | My profile |
| PUT  | `/users/me` | Update my profile |
| POST | `/users/me/avatar` | Upload avatar |
| GET  | `/users/me/settings` | My preferences |
| PUT  | `/users/me/settings` | Update preferences |
| GET  | `/users` | List all users (admin) |
| GET  | `/users/{id}` | Get user (admin) |
| PUT  | `/users/{id}` | Update user (admin) |
| DELETE | `/users/{id}` | Delete user (admin) |

### AI Providers
| Method | Path | Description |
|--------|------|-------------|
| GET  | `/ai/providers` | List my providers |
| POST | `/ai/providers` | Add provider (auto-detect type) |
| GET  | `/ai/providers/{id}` | Get provider |
| PUT  | `/ai/providers/{id}` | Update provider |
| DELETE | `/ai/providers/{id}` | Delete provider |
| POST | `/ai/providers/{id}/test` | Test connectivity + latency |
| GET  | `/ai/models` | List available models |

### Conversations & Chat
| Method | Path | Description |
|--------|------|-------------|
| GET  | `/ai/conversations` | List conversations |
| POST | `/ai/conversations` | Create conversation |
| GET  | `/ai/conversations/{id}` | Get with messages |
| PUT  | `/ai/conversations/{id}` | Update title/settings |
| DELETE | `/ai/conversations/{id}` | Delete conversation |
| POST | `/ai/chat` | **Sync chat** |
| POST | `/ai/chat/stream` | **Streaming chat (SSE)** |

### Voice
| Method | Path | Description |
|--------|------|-------------|
| POST | `/ai/voice/transcribe` | Audio file → text (STT) |
| POST | `/ai/voice/speak` | Text → audio bytes (TTS) |
| POST | `/ai/voice/chat` | Full voice round-trip (STT→AI→TTS) |

### Dashboard
| Method | Path | Description |
|--------|------|-------------|
| GET | `/dashboard/stats` | Platform statistics |
| GET | `/dashboard/charts` | Time-series chart data |
| GET | `/dashboard/activity` | Recent activity feed |
| GET | `/dashboard/audit-logs` | Full audit log (admin) |

### Notifications
| Method | Path | Description |
|--------|------|-------------|
| GET | `/notifications` | List notifications |
| GET | `/notifications/unread-count` | Unread badge count |
| PUT | `/notifications/{id}/read` | Mark one as read |
| PUT | `/notifications/read-all` | Mark all as read |
| DELETE | `/notifications/{id}` | Delete notification |

### Files
| Method | Path | Description |
|--------|------|-------------|
| POST | `/files/upload` | Upload file |
| GET  | `/files` | List my files |
| GET  | `/files/{id}` | File metadata |
| DELETE | `/files/{id}` | Delete file |

### Settings
| Method | Path | Description |
|--------|------|-------------|
| GET | `/settings` | All system settings |
| PUT | `/settings` | Update settings (admin) |

---

## 💬 Frontend Integration Examples

### Standard Chat
```javascript
const res = await fetch('/api/v1/ai/chat', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' },
  body: JSON.stringify({ message: 'Hello!', stream: false }),
});
const { data } = await res.json();
console.log(data.message.content);
```

### Streaming Chat (SSE)
```javascript
const res = await fetch('/api/v1/ai/chat/stream', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' },
  body: JSON.stringify({ message: 'Tell me a story' }),
});
const reader = res.body.getReader();
const decoder = new TextDecoder();
while (true) {
  const { done, value } = await reader.read();
  if (done) break;
  const lines = decoder.decode(value).split('\n');
  for (const line of lines) {
    if (line.startsWith('data: ') && line !== 'data: [DONE]') {
      const event = JSON.parse(line.slice(6));
      if (event.type === 'chunk') process.stdout.write(event.content);
    }
  }
}
```

### Voice Recording → Transcription
```javascript
// After recording, send as multipart
const form = new FormData();
form.append('audio', audioBlob, 'recording.webm');
form.append('language', 'en');
const res = await fetch('/api/v1/ai/voice/transcribe', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}` },
  body: form,
});
const { data } = await res.json();
console.log(data.text); // transcribed text
```

### Full Voice Chat (STT → AI → TTS)
```javascript
const form = new FormData();
form.append('audio', audioBlob, 'voice.webm');
const res = await fetch('/api/v1/ai/voice/chat', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}` },
  body: form,
});
const { data } = await res.json();
// Play AI voice response
const audioData = atob(data.audio_base64);
const audioArray = new Uint8Array(audioData.length).map((_, i) => audioData.charCodeAt(i));
new Audio(URL.createObjectURL(new Blob([audioArray], { type: 'audio/mpeg' }))).play();
```

---

## 🧪 Running Tests

```bash
pytest                        # run all tests
pytest tests/test_auth.py     # single file
pytest -v --tb=long           # verbose output
pytest --cov=app --cov-report=html  # coverage report
```

---

## 🐳 Docker

```bash
# Development
docker compose up --build

# Production
docker build -t ai-backend .
docker run -p 8000:8000 --env-file .env ai-backend
```

---

## 🔒 Security Features

- **JWT** access tokens (30 min) + refresh tokens (30 days) with rotation
- **bcrypt** password hashing (cost factor 12)
- **Fernet** AES encryption for stored API keys
- One-way **SHA-256** hash for password reset / email verification tokens
- **Rate limiting** per endpoint (configurable via env vars)
- **Security headers**: X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy
- **Soft deletes** — users are never hard-deleted
- **Audit log** — every significant action is recorded
- **CORS** — configurable allowed origins

---

## 📦 Placing next to your Frontend

```
project/
├── frontend/          ← your existing frontend
└── backend/           ← this folder
    ├── app/
    ├── .env
    └── ...
```

Frontend `.env` / config:
```
VITE_API_URL=http://localhost:8000/api/v1
# or
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```
