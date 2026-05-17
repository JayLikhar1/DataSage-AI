# DataSage AI

An AI-powered data analysis platform that lets you upload datasets (CSV/XLSX/JSON), get automated insights, visualizations, anomaly detection, forecasting, and chat with your data — all running locally.

---

## Screenshots

### Landing Page
![Landing](images/Screenshot%202026-05-17%20131439.png)

### Sign Up
![Signup](images/Screenshot%202026-05-17%20131501.png)

### Workspace
![Workspace](images/Screenshot%202026-05-17%20131521.png)

### Upload Dataset
![Upload](images/Screenshot%202026-05-17%20131531.png)

### Analyzing Dataset
![Analyzing](images/Screenshot%202026-05-17%20131552.png)

### Dashboard — Executive Summary & KPIs
![Dashboard](images/Screenshot%202026-05-17%20131618.png)

### AI Insights & Charts
![Insights](images/Screenshot%202026-05-17%20131631.png)

### Cleaning Suggestions
![Cleaning](images/Screenshot%202026-05-17%20131702.png)

### Dataset Preview
![Preview](images/Screenshot%202026-05-17%20131741.png)

### Chat with Dataset
![Chat](images/Screenshot%202026-05-17%20131938.png)

### Dataset History
![History](images/Screenshot%202026-05-17%20131950.png)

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

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env   # or create manually (see below)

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
UPLOAD_DIR=./uploads
MAX_UPLOAD_MB=50
```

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
├── frontend/
│   └── src/
│       ├── pages/          # Login, Signup, Upload, Workspace, History
│       ├── components/     # ChartCard, ChatPanel, KpiGrid, Layout
│       └── lib/            # API client, auth context
└── images/                 # Screenshots
```

---

## Notes

- The `emergentintegrations` package (original cloud LLM) is replaced by a local Ollama shim in `backend/emergentintegrations/llm/chat.py`
- MongoDB must be running before starting the backend
- No API keys required — fully local setup
