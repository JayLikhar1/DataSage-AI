"""Auth routes."""
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Depends
from models import SignupRequest, LoginRequest, AuthResponse, UserPublic
from auth import hash_password, verify_password, create_token, get_current_user
from db import users_col

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/signup", response_model=AuthResponse)
async def signup(payload: SignupRequest):
    existing = await users_col.find_one({"email": payload.email.lower()}, {"_id": 0})
    if existing:
        raise HTTPException(400, "Email already registered")
    user_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    doc = {
        "id": user_id,
        "email": payload.email.lower(),
        "password": hash_password(payload.password),
        "name": payload.name or payload.email.split("@")[0],
        "created_at": now.isoformat(),
    }
    await users_col.insert_one(doc)
    token = create_token(user_id)
    return AuthResponse(
        token=token,
        user=UserPublic(
            id=user_id, email=doc["email"], name=doc["name"], created_at=now
        ),
    )


@router.post("/login", response_model=AuthResponse)
async def login(payload: LoginRequest):
    user = await users_col.find_one({"email": payload.email.lower()}, {"_id": 0})
    if not user or not verify_password(payload.password, user["password"]):
        raise HTTPException(401, "Invalid email or password")
    token = create_token(user["id"])
    created = user["created_at"]
    if isinstance(created, str):
        created = datetime.fromisoformat(created)
    return AuthResponse(
        token=token,
        user=UserPublic(
            id=user["id"],
            email=user["email"],
            name=user.get("name"),
            created_at=created,
        ),
    )


@router.get("/me", response_model=UserPublic)
async def me(current=Depends(get_current_user)):
    created = current["created_at"]
    if isinstance(created, str):
        created = datetime.fromisoformat(created)
    return UserPublic(
        id=current["id"],
        email=current["email"],
        name=current.get("name"),
        created_at=created,
    )
