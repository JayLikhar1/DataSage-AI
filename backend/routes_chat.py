"""Chat-with-dataset SSE streaming routes."""
import json
import uuid
import logging
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from jose import jwt, JWTError

import analyzer
import agents
from db import datasets_col, chat_col, users_col
from auth import get_current_user, JWT_SECRET, JWT_ALG
from models import ChatMessageIn

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/datasets", tags=["chat"])


async def _resolve_user_from_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
        uid = payload.get("sub")
    except JWTError:
        raise HTTPException(401, "Invalid token")
    user = await users_col.find_one({"id": uid}, {"_id": 0, "password": 0})
    if not user:
        raise HTTPException(401, "User not found")
    return user


async def _get_dataset(dataset_id: str, user_id: str) -> dict:
    d = await datasets_col.find_one(
        {"id": dataset_id, "user_id": user_id}, {"_id": 0}
    )
    if not d:
        raise HTTPException(404, "Dataset not found")
    return d


@router.get("/{dataset_id}/chat-history")
async def chat_history(dataset_id: str, current=Depends(get_current_user)):
    await _get_dataset(dataset_id, current["id"])
    cur = chat_col.find(
        {"dataset_id": dataset_id, "user_id": current["id"]}, {"_id": 0}
    ).sort("created_at", 1)
    out = []
    async for m in cur:
        out.append(
            {
                "id": m["id"],
                "role": m["role"],
                "content": m["content"],
                "created_at": m["created_at"],
            }
        )
    return out


@router.post("/{dataset_id}/chat")
async def chat_send(
    dataset_id: str, payload: ChatMessageIn, current=Depends(get_current_user)
):
    """Non-streaming chat endpoint (returns full reply)."""
    d = await _get_dataset(dataset_id, current["id"])
    df = analyzer.load_dataframe(d["storage_path"], d["file_type"])
    schema = analyzer.schema_summary(df)
    context = analyzer.compact_context(df, schema)

    # Save user message
    now = datetime.now(timezone.utc).isoformat()
    user_msg = {
        "id": str(uuid.uuid4()),
        "dataset_id": dataset_id,
        "user_id": current["id"],
        "role": "user",
        "content": payload.message,
        "created_at": now,
    }
    await chat_col.insert_one(dict(user_msg))

    history_cur = chat_col.find(
        {"dataset_id": dataset_id, "user_id": current["id"]}, {"_id": 0}
    ).sort("created_at", 1)
    history = []
    async for m in history_cur:
        history.append({"role": m["role"], "content": m["content"]})

    chunks: List[str] = []
    async for piece in agents.chat_stream(
        dataset_id, context, history[:-1], payload.message
    ):
        chunks.append(piece)
    reply = "".join(chunks).strip()

    asst_msg = {
        "id": str(uuid.uuid4()),
        "dataset_id": dataset_id,
        "user_id": current["id"],
        "role": "assistant",
        "content": reply,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await chat_col.insert_one(dict(asst_msg))
    return {"id": asst_msg["id"], "role": "assistant", "content": reply}


@router.get("/{dataset_id}/chat/stream")
async def chat_stream(
    dataset_id: str,
    message: str = Query(...),
    token: str = Query(...),
):
    """SSE streaming endpoint. Token in query because EventSource cannot set headers."""
    user = await _resolve_user_from_token(token)
    d = await _get_dataset(dataset_id, user["id"])
    df = analyzer.load_dataframe(d["storage_path"], d["file_type"])
    schema = analyzer.schema_summary(df)
    context = analyzer.compact_context(df, schema)

    # save user message immediately
    user_msg = {
        "id": str(uuid.uuid4()),
        "dataset_id": dataset_id,
        "user_id": user["id"],
        "role": "user",
        "content": message,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await chat_col.insert_one(dict(user_msg))

    history_cur = chat_col.find(
        {"dataset_id": dataset_id, "user_id": user["id"]}, {"_id": 0}
    ).sort("created_at", 1)
    history = []
    async for m in history_cur:
        history.append({"role": m["role"], "content": m["content"]})

    async def gen():
        full = []
        try:
            async for piece in agents.chat_stream(
                dataset_id, context, history[:-1], message
            ):
                full.append(piece)
                data = json.dumps({"chunk": piece})
                yield f"data: {data}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        reply = "".join(full).strip()
        asst_msg = {
            "id": str(uuid.uuid4()),
            "dataset_id": dataset_id,
            "user_id": user["id"],
            "role": "assistant",
            "content": reply,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        await chat_col.insert_one(dict(asst_msg))
        yield f"data: {json.dumps({'done': True, 'id': asst_msg['id']})}\n\n"

    return StreamingResponse(gen(), media_type="text/event-stream")
