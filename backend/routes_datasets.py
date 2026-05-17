"""Dataset upload, list, analysis, and report routes."""
import os
import uuid
import aiofiles
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.responses import Response
import logging

import analyzer
import agents
import pdf_report
from db import datasets_col
from auth import get_current_user
from models import DatasetListItem, AnalysisResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/datasets", tags=["datasets"])

UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "/app/backend/uploads")
MAX_MB = int(os.environ.get("MAX_UPLOAD_MB", "50"))
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXT = {"csv", "xlsx", "xls", "json"}


def _ext(name: str) -> str:
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


@router.post("/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    current=Depends(get_current_user),
):
    ext = _ext(file.filename or "")
    if ext not in ALLOWED_EXT:
        raise HTTPException(400, f"Unsupported file type .{ext}")
    user_id = current["id"]
    dataset_id = str(uuid.uuid4())
    safe_name = f"{dataset_id}.{ext}"
    storage_path = os.path.join(UPLOAD_DIR, safe_name)

    # Stream to disk
    size = 0
    async with aiofiles.open(storage_path, "wb") as out:
        while True:
            chunk = await file.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > MAX_MB * 1024 * 1024:
                await out.close()
                os.remove(storage_path)
                raise HTTPException(413, f"File exceeds {MAX_MB}MB limit")
            await out.write(chunk)

    file_type = "xlsx" if ext in ("xlsx", "xls") else ext

    try:
        df = analyzer.load_dataframe(storage_path, file_type)
    except Exception as e:
        os.remove(storage_path)
        raise HTTPException(400, f"Failed to parse file: {e}")

    schema = analyzer.schema_summary(df)
    now = datetime.now(timezone.utc)
    doc = {
        "id": dataset_id,
        "user_id": user_id,
        "filename": file.filename,
        "storage_path": storage_path,
        "file_type": file_type,
        "size_bytes": size,
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "column_names": [str(c) for c in df.columns],
        "column_types": schema["types"],
        "created_at": now.isoformat(),
    }
    await datasets_col.insert_one(doc)
    return {
        "id": dataset_id,
        "filename": file.filename,
        "rows": doc["rows"],
        "columns": doc["columns"],
        "file_type": file_type,
        "created_at": now,
    }


@router.get("", response_model=List[DatasetListItem])
async def list_datasets(current=Depends(get_current_user)):
    cur = datasets_col.find(
        {"user_id": current["id"]},
        {"_id": 0, "storage_path": 0, "column_types": 0, "column_names": 0},
    ).sort("created_at", -1)
    items = []
    async for d in cur:
        ca = d.get("created_at")
        if isinstance(ca, str):
            ca = datetime.fromisoformat(ca)
        items.append(
            DatasetListItem(
                id=d["id"],
                filename=d["filename"],
                rows=d["rows"],
                columns=d["columns"],
                file_type=d["file_type"],
                created_at=ca,
            )
        )
    return items


async def _get_dataset_or_404(dataset_id: str, user_id: str) -> dict:
    d = await datasets_col.find_one(
        {"id": dataset_id, "user_id": user_id}, {"_id": 0}
    )
    if not d:
        raise HTTPException(404, "Dataset not found")
    return d


@router.get("/{dataset_id}")
async def get_dataset(dataset_id: str, current=Depends(get_current_user)):
    d = await _get_dataset_or_404(dataset_id, current["id"])
    ca = d.get("created_at")
    if isinstance(ca, str):
        ca = datetime.fromisoformat(ca)
    return {
        "id": d["id"],
        "filename": d["filename"],
        "rows": d["rows"],
        "columns": d["columns"],
        "file_type": d["file_type"],
        "column_names": d["column_names"],
        "column_types": d["column_types"],
        "created_at": ca,
    }


@router.delete("/{dataset_id}")
async def delete_dataset(dataset_id: str, current=Depends(get_current_user)):
    d = await _get_dataset_or_404(dataset_id, current["id"])
    try:
        if os.path.exists(d["storage_path"]):
            os.remove(d["storage_path"])
    except Exception:
        pass
    await datasets_col.delete_one({"id": dataset_id, "user_id": current["id"]})
    return {"ok": True}


@router.get("/{dataset_id}/analysis", response_model=AnalysisResponse)
async def analyze(dataset_id: str, current=Depends(get_current_user)):
    d = await _get_dataset_or_404(dataset_id, current["id"])
    df = analyzer.load_dataframe(d["storage_path"], d["file_type"])
    schema = analyzer.schema_summary(df)
    ov = analyzer.overview(df)
    cleaning = analyzer.cleaning_suggestions(df, schema)
    corrs = analyzer.correlations(df)
    nstats = analyzer.numeric_summaries(df)
    kpis = analyzer.build_kpis(df, schema)
    charts = analyzer.pick_charts(df, schema)
    anomalies = analyzer.detect_anomalies(df)
    forecast = analyzer.forecast_series(df, schema)
    context = analyzer.compact_context(df, schema)

    insights = await agents.generate_insights(dataset_id, context, corrs, nstats)
    charts = await agents.generate_chart_explanations(dataset_id, context, charts)
    exec_summary = await agents.generate_executive_summary(
        dataset_id, context, insights, anomalies, forecast
    )

    return AnalysisResponse(
        dataset={
            "id": d["id"],
            "filename": d["filename"],
            "rows": d["rows"],
            "columns": d["columns"],
            "file_type": d["file_type"],
            "preview": analyzer.dataset_preview(df, 8),
        },
        overview=ov,
        cleaning=cleaning,
        insights=insights,
        charts=charts,
        anomalies=anomalies,
        forecast=forecast,
        executive_summary=exec_summary,
        kpis=kpis,
    )


@router.get("/{dataset_id}/report.pdf")
async def export_pdf(dataset_id: str, current=Depends(get_current_user)):
    d = await _get_dataset_or_404(dataset_id, current["id"])
    df = analyzer.load_dataframe(d["storage_path"], d["file_type"])
    schema = analyzer.schema_summary(df)
    ov = analyzer.overview(df)
    kpis = analyzer.build_kpis(df, schema)
    corrs = analyzer.correlations(df)
    nstats = analyzer.numeric_summaries(df)
    anomalies = analyzer.detect_anomalies(df)
    forecast = analyzer.forecast_series(df, schema)
    context = analyzer.compact_context(df, schema)

    insights = await agents.generate_insights(dataset_id, context, corrs, nstats)
    exec_summary = await agents.generate_executive_summary(
        dataset_id, context, insights, anomalies, forecast
    )
    pdf_bytes = pdf_report.build_pdf(
        filename=d["filename"],
        dataset={"filename": d["filename"], "rows": d["rows"], "columns": d["columns"]},
        overview=ov,
        kpis=kpis,
        insights=insights,
        anomalies=anomalies,
        forecast=forecast,
        executive_summary=exec_summary,
    )
    fname = (d["filename"] or "report").rsplit(".", 1)[0] + "_datasage_report.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )
