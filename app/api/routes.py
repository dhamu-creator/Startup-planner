from fastapi import APIRouter, HTTPException, Depends, Response, UploadFile, File, Form, Header
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from time import time
from datetime import datetime, timedelta
import hashlib
from io import BytesIO

from app.schemas import (
    AnalysisRequest,
    AnalysisResponse,
    UsageSummary,
    CompetitiveIntelResponse,
    ReportRequest,
    PdfExportRequest,
)
from app.services.groq import analyze_startup, analyze_competition
from app.core.database import get_db
from app.models import Analysis, Analytics, ApiKey
from app.utils.cache import cache_get, cache_set
from app.utils.pdf_export import generate_analysis_pdf, generate_custom_report_pdf
from app.utils.email_service import send_analysis_email
from app.utils.logger import logger
from app.utils.webhooks import trigger_webhooks
from pypdf import PdfReader

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/api/analyze", response_model=AnalysisResponse)
def analyze(
    req: AnalysisRequest,
    db: Session = Depends(get_db),
    api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> dict:
    idea = req.idea.strip()
    if not idea:
        raise HTTPException(status_code=400, detail="Startup idea is required.")

    api_key_user_id = None
    if api_key:
        api_key_user_id = _get_api_key_user_id(api_key, db)

    # Try cache first
    cache_key = f"analysis:{hash(idea)}:{req.language or 'default'}:{req.mode or 'Standard'}"
    cached = cache_get(cache_key)
    if cached:
        logger.info("Cache hit", idea_hash=hash(idea))
        return cached

    try:
        start_time = time()
        result = analyze_startup(idea, req.language, req.mode or "Standard")
        response_time_ms = (time() - start_time) * 1000

        # Save to database
        analysis = Analysis(
            user_id=api_key_user_id,
            idea=idea,
            language=req.language or "English",
            result=result,
            response_time_ms=response_time_ms,
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)

        # Cache the result
        response_data = {
            "id": analysis.id,
            "idea": analysis.idea,
            "result": result,
            "language": analysis.language,
            "model_used": analysis.model_used,
            "response_time_ms": analysis.response_time_ms,
            "created_at": analysis.created_at.isoformat(),
        }
        cache_set(cache_key, response_data, ttl=86400)

        # Log analytics
        event = Analytics(
            user_id=api_key_user_id,
            event="analysis_completed",
            metadata_json=f"idea_hash={hash(idea)}",
        )
        db.add(event)
        db.commit()

        trigger_webhooks(
            db,
            api_key_user_id,
            "analysis.completed",
            {"analysis_id": analysis.id, "idea": analysis.idea},
        )

        logger.info("Analysis completed", analysis_id=analysis.id, response_time_ms=response_time_ms)
        return response_data

    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("Analysis failed", error=str(exc))
        raise HTTPException(status_code=500, detail=f"Groq request failed: {exc}") from exc


@router.post("/api/analyze/pdf")
def analyze_and_export_pdf(req: PdfExportRequest, db: Session = Depends(get_db)):
    try:
        pdf_buffer = generate_analysis_pdf(
            req.idea, 
            req.analysis, 
            bmc=req.bmc, 
            brand=req.brand, 
            financials=req.financials, 
            chart_image=req.chart_image
        )

        return StreamingResponse(
            iter([pdf_buffer.getvalue()]),
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment;filename=analysis.pdf"},
        )
    except Exception as exc:
        logger.error("PDF Export failed", error=str(exc))
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/api/analyze/email")
def analyze_and_email(req: AnalysisRequest, email: str, db: Session = Depends(get_db)):
    idea = req.idea.strip()
    if not idea:
        raise HTTPException(status_code=400, detail="Startup idea is required.")

    try:
        result = analyze_startup(idea, req.language)
        send_analysis_email(email, result)
        return {"message": f"Analysis sent to {email}"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/api/analyze/competitive", response_model=CompetitiveIntelResponse)
def analyze_competitive(req: AnalysisRequest) -> dict:
    idea = req.idea.strip()
    if not idea:
        raise HTTPException(status_code=400, detail="Startup idea is required.")

    try:
        data = analyze_competition(idea, req.language)
        return {
            "summary": data.get("summary", ""),
            "competitors": data.get("competitors", []),
            "swot": data.get("swot", {}),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/api/analyze/upload", response_model=AnalysisResponse)
def analyze_upload(
    file: UploadFile = File(...),
    language: str | None = Form(default=None),
    db: Session = Depends(get_db),
    api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> dict:
    if file.content_type not in {"application/pdf"}:
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    api_key_user_id = None
    if api_key:
        api_key_user_id = _get_api_key_user_id(api_key, db)

    raw = file.file.read()
    text = _extract_pdf_text(raw)
    if not text:
        raise HTTPException(status_code=400, detail="No readable text found in PDF.")

    prompt = f"Analyze this startup pitch deck:\n{text[:6000]}"
    start_time = time()
    result = analyze_startup(prompt, language)
    response_time_ms = (time() - start_time) * 1000

    analysis = Analysis(
        user_id=api_key_user_id,
        idea=file.filename,
        language=language or "English",
        result=result,
        response_time_ms=response_time_ms,
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    trigger_webhooks(
        db,
        api_key_user_id,
        "analysis.completed",
        {"analysis_id": analysis.id, "idea": analysis.idea},
    )

    return {
        "id": analysis.id,
        "idea": analysis.idea,
        "result": analysis.result,
        "language": analysis.language,
        "model_used": analysis.model_used,
        "response_time_ms": analysis.response_time_ms,
        "created_at": analysis.created_at,
    }


@router.get("/api/metrics/summary", response_model=UsageSummary)
def usage_summary(db: Session = Depends(get_db)) -> dict:
    total_analyses = db.query(Analysis).count()
    total_users = db.query(ApiKey.user_id).distinct().count()
    avg_latency = db.query(Analysis.response_time_ms).all()
    avg_latency_ms = 0.0
    if avg_latency:
        avg_latency_ms = sum(x[0] for x in avg_latency if x[0]) / max(len(avg_latency), 1)

    cutoff = datetime.utcnow() - timedelta(days=7)
    rows = db.query(Analysis.created_at).filter(Analysis.created_at >= cutoff).all()
    day_counts: dict[str, int] = {}
    for (created_at,) in rows:
        day_key = created_at.date().isoformat()
        day_counts[day_key] = day_counts.get(day_key, 0) + 1

    last_7_days = [{"date": k, "count": v} for k, v in sorted(day_counts.items())]

    return {
        "total_analyses": total_analyses,
        "total_users": total_users,
        "average_latency_ms": round(avg_latency_ms, 2),
        "last_7_days": last_7_days,
    }


@router.post("/api/report/pdf")
def build_report_pdf(payload: ReportRequest):
    if not payload.sections:
        raise HTTPException(status_code=400, detail="At least one section is required.")

    sections = [section.model_dump() for section in payload.sections]
    pdf_buffer = generate_custom_report_pdf(payload.title, sections)

    return StreamingResponse(
        iter([pdf_buffer.getvalue()]),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment;filename=report.pdf"},
    )


def _hash_api_key(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def _get_api_key_user_id(api_key: str, db: Session) -> int:
    key_hash = _hash_api_key(api_key)
    db_key = db.query(ApiKey).filter(ApiKey.key_hash == key_hash, ApiKey.revoked == False).first()
    if not db_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    db_key.last_used_at = datetime.utcnow()
    db.commit()
    return db_key.user_id


def _extract_pdf_text(raw: bytes) -> str:
    reader = PdfReader(BytesIO(raw))
    chunks = []
    for page in reader.pages[:8]:
        text = page.extract_text() or ""
        chunks.append(text)
    return "\n".join(chunks).strip()
