"""DataSage AI — FastAPI server.

Single consolidated backend exposing all API routes under /api.
"""
import os
import logging
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

# Import routers AFTER loading env so modules see env vars
from routes_auth import router as auth_router  # noqa: E402
from routes_datasets import router as datasets_router  # noqa: E402
from routes_chat import router as chat_router  # noqa: E402

app = FastAPI(title="DataSage AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("datasage")


@app.get("/api/")
async def root():
    return {
        "service": "DataSage AI",
        "status": "online",
        "model": "gemini-2.5-flash",
    }


@app.get("/api/health")
async def health():
    return {"ok": True}


app.include_router(auth_router)
app.include_router(datasets_router)
app.include_router(chat_router)
