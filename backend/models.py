"""Pydantic models for DataSage AI."""
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import List, Optional, Any, Dict
from datetime import datetime, timezone
import uuid


def _now():
    return datetime.now(timezone.utc)


def _id():
    return str(uuid.uuid4())


# --- Auth ---
class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    name: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserPublic(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    email: EmailStr
    name: Optional[str] = None
    created_at: datetime


class AuthResponse(BaseModel):
    token: str
    user: UserPublic


# --- Datasets ---
class DatasetMeta(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=_id)
    user_id: str
    filename: str
    storage_path: str
    file_type: str  # csv | xlsx | json
    size_bytes: int
    rows: int
    columns: int
    column_names: List[str]
    column_types: Dict[str, str]
    created_at: datetime = Field(default_factory=_now)


class DatasetListItem(BaseModel):
    id: str
    filename: str
    rows: int
    columns: int
    file_type: str
    created_at: datetime


# --- Chat ---
class ChatMessageIn(BaseModel):
    message: str


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=_id)
    dataset_id: str
    user_id: str
    role: str  # 'user' | 'assistant'
    content: str
    created_at: datetime = Field(default_factory=_now)


# --- Analysis output (returned shape only) ---
class AnalysisResponse(BaseModel):
    dataset: Dict[str, Any]
    overview: Dict[str, Any]
    cleaning: Dict[str, Any]
    insights: List[Dict[str, Any]]
    charts: List[Dict[str, Any]]
    anomalies: Dict[str, Any]
    forecast: Optional[Dict[str, Any]] = None
    executive_summary: str
    kpis: List[Dict[str, Any]]
