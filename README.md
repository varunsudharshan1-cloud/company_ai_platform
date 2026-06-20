# Company Intelligence Agentic AI Platform (POC)

Local proof-of-concept for agentic company intelligence research from a website URL.

## Stack

- **Frontend:** Next.js + TypeScript + Tailwind CSS
- **Backend:** FastAPI + LangGraph + SQLite
- **Optional:** OpenAI, Tavily/Serper, local Qdrant

## Quick Start

### 1. Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend

```powershell
cd frontend
npm install
copy .env.example .env.local
npm run dev
```

Open:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Health: http://localhost:8000/health

## Environment Variables

Copy `backend/.env.example` to `backend/.env` and add keys when ready:

- `OPENAI_API_KEY` — required for full LLM extraction and chat
- `TAVILY_API_KEY` or `SERPER_API_KEY` — optional external search

Without OpenAI, the app still crawls the website and produces a basic fallback report.

## Project Structure

```
backend/app/     FastAPI, agents, services, repositories
frontend/        Next.js UI
prompt.md        Full product specification
```

## Run an Analysis

1. Go to `/analyze`
2. Enter a company URL
3. Watch progress at `/analysis/{id}`
4. View report at `/report/{id}`
