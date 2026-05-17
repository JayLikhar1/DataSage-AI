# DataSage AI — Product Requirements Document

## Original problem statement
Build a production-grade autonomous AI-powered data analytics platform
("DataSage AI — Autonomous Multi-Agent AI Data Analyst Platform"). Users
upload datasets (CSV/XLSX/JSON), AI agents automatically analyse them,
generate visualisations, detect anomalies, forecast trends, answer
natural-language questions, and produce AI-generated reports.

## Architecture (adapted to Emergent platform)
- **Frontend**: React (CRA) + Tailwind + Recharts + Phosphor icons
- **Backend**: single consolidated FastAPI service (Node gateway + Python AI engine merged)
- **Database**: MongoDB (users, datasets, chat_messages)
- **Storage**: local disk at `/app/backend/uploads/`
- **LLM**: Gemini 2.5 Flash via Emergent universal LLM key (`emergentintegrations`)
- **Auth**: JWT + bcrypt

## User personas
1. **Business analyst / PM** — drops a CSV, wants insights and charts immediately.
2. **Executive** — wants a 3-paragraph PDF summary with KPIs.
3. **Data scientist** — uses the chat to drill into anomalies and forecasts.

## Core API surface
- `POST /api/auth/signup`, `POST /api/auth/login`, `GET /api/auth/me`
- `POST /api/datasets/upload` (multipart)
- `GET /api/datasets`, `GET /api/datasets/{id}`, `DELETE /api/datasets/{id}`
- `GET /api/datasets/{id}/analysis` — runs schema/stats/anomaly/forecast + LLM insights/summary/chart-explanations
- `GET /api/datasets/{id}/report.pdf` — executive PDF
- `POST /api/datasets/{id}/chat` — non-streaming chat
- `GET /api/datasets/{id}/chat/stream` — SSE streaming
- `GET /api/datasets/{id}/chat-history`

## Implemented (2026-02)
- JWT auth (signup/login/me), bcrypt password hashing
- Upload (CSV/XLSX/JSON) with size + type validation, stored on disk
- Dataset schema inference (numeric / categorical / datetime / text) — fixed for pandas 2.x string dtype
- Cleaning suggestions (drop_duplicates, fill_median/mode/unknown)
- Numeric stats, correlations, KPI extraction
- Auto-chart picker (line, bar, histogram, scatter, pie)
- LLM-generated insights (5 per dataset) with severity
- LLM-generated 1-line chart explanations
- LLM-generated 3-paragraph executive summary
- Anomaly detection via Isolation Forest with severity ranking + top-30 sample
- Forecast via LinearRegression with 95% CI confidence bands
- Conversational chat-with-dataset (SSE streaming + chat history)
- PDF executive report (KPI table, overview, insights, anomalies, forecast)
- Landing page with hero + agent showcase + terminal demo
- Login / Signup split-screen pages
- Workspace dashboard (exec summary + KPIs + insights + charts + forecast + anomaly table + cleaning + preview + chat panel)
- Dataset history table with delete

## Design system
- Swiss high-contrast dark theme, obsidian (#0A0A0A) + signal orange (#FF4500)
- Chivo (display) + IBM Plex Sans (body) + IBM Plex Mono (data) via Google Fonts
- Zero border-radius, 1px grid borders, no rounded corners
- Phosphor icons throughout

## Backlog (P1, deferred from first MVP)
- LangGraph-style multi-agent orchestration (currently sequential agent calls)
- ChromaDB vector memory for cross-session continuity
- Python execution sandbox for AI-generated code (safe pandas/numpy whitelist)
- Excel export (alongside PDF)
- Real-time token-by-token Gemini streaming (currently chunked simulation)
- Multi-file dataset comparison
- Role-based access / team sharing
- Prophet/ARIMA in addition to LinearRegression
- Auto-cleaning execution (currently only suggestions)
- AI-generated SQL queries on tabular data
- Dataset tagging and search

## P2 / nice-to-have
- Dark/light theme toggle
- Rate limiting middleware
- Logging dashboard
- Dockerfiles + production deploy guide

## Next actions
1. Run testing agent on backend + frontend end-to-end flows
2. Address any blocking issues from test report
3. Iterate based on user feedback
