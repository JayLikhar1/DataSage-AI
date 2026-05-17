# DataSage AI

An AI-powered data analysis platform that lets you upload datasets (CSV/XLSX/JSON), get automated insights, visualizations, anomaly detection, forecasting, and chat with your data — all running locally.

---

## Tech Stack

- **Frontend** — React 19, Tailwind CSS, shadcn/ui, Recharts
- **Backend** — FastAPI, Python 3.12, Motor (async MongoDB)
- **Database** — MongoDB
- **LLM** — Local Ollama (`qwen2.5:0.5b`) — no API keys required
- **Auth** — JWT-based authentication

---

## Features

- Upload CSV, XLSX, or JSON datasets
- Automated data analysis — stats, correlations, anomaly detection, forecasting
- AI-generated insights and executive summary
- Interactive charts and KPI dashboard
- Chat with your data using natural language
- PDF report export
- User authentication (signup/login)

---

## Prerequisites

- Python 3.9+
- Node.js 18+ and Yarn
- MongoDB (running locally on port 27017)
- [Ollama](https://ollama.com) with `qwen2.5:0.5b` pulled

---

## Setup & Run

### 1. Pull the Ollama model

```bash
ollama pull qwen2.5:0.5b
```

### 2. Backend

```bash
cd backend

# Create .env file
cp .env.example .env   # or create manually (see below)

# Install dependencies
pip install -r requirements.txt

# Start the server
python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

**Backend `.env` file:**

```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=datasage
JWT_SECRET=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=168
CORS_ORIGINS=http://localhost:3000
```

> `EMERGENT_LLM_KEY` is not required — the app uses local Ollama.

### 3. Frontend

```bash
cd frontend

# Create .env file
echo "REACT_APP_BACKEND_URL=http://localhost:8001" > .env

# Install dependencies
yarn install

# Start the dev server
yarn start
```

The app will open at **http://localhost:3000**.

---

## Project Structure

```
├── backend/
│   ├── server.py           # FastAPI app entry point
│   ├── routes_auth.py      # Auth endpoints (signup/login/me)
│   ├── routes_datasets.py  # Dataset upload & analysis endpoints
│   ├── routes_chat.py      # Chat/SSE endpoints
│   ├── agents.py           # LLM agent calls
│   ├── analyzer.py         # Data analysis logic (pandas/sklearn)
│   ├── models.py           # Pydantic models
│   ├── auth.py             # JWT utilities
│   ├── db.py               # MongoDB connection
│   ├── pdf_report.py       # PDF export
│   └── emergentintegrations/
│       └── llm/chat.py     # Ollama shim (replaces cloud LLM)
└── frontend/
    └── src/
        ├── pages/          # Login, Signup, Upload, Workspace, History
        ├── components/     # ChartCard, ChatPanel, KpiGrid, Layout
        └── lib/            # API client, auth context
```

---

## Notes

- The `emergentintegrations` package (original cloud LLM) is replaced by a local Ollama shim in `backend/emergentintegrations/llm/chat.py`
- PostHog analytics errors in the browser console are harmless — blocked by ad blockers
- MongoDB must be running before starting the backend
