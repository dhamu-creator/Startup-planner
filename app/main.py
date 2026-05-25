import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.api.routes import router as analyze_router
from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.payment import router as payment_router
from app.api.keys import router as keys_router
from app.api.orgs import router as orgs_router
from app.api.templates import router as templates_router
from app.api.webhooks import router as webhooks_router
from app.core.database import Base, engine
from app.utils.logger import logger

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")
INDEX_FILE = os.path.join(FRONTEND_DIR, "index.html")
CHATBOT_FILE = os.path.join(FRONTEND_DIR, "chatbot.html")

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("Application startup", version="2.1.0")
    yield
    logger.info("Application shutdown")

app = FastAPI(
    title="Startup Planner AI",
    description="Enterprise-grade AI startup analysis platform",
    version="2.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request, exc):
    return {"detail": f"Rate limit exceeded. {exc.detail}"}


# Routes
app.include_router(analyze_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(payment_router)
app.include_router(keys_router)
app.include_router(orgs_router)
app.include_router(templates_router)
app.include_router(webhooks_router)


@app.get("/")
def read_index() -> FileResponse:
    return FileResponse(CHATBOT_FILE)


@app.get("/chat")
def read_chatbot() -> FileResponse:
    return FileResponse(CHATBOT_FILE)


@app.get("/dashboard")
def read_dashboard() -> FileResponse:
    return FileResponse(INDEX_FILE)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": "2.1.0"}


@app.get("/api/version")
def get_version() -> dict:
    return {"version": "2.1.0", "features": [
        "authentication",
        "rate_limiting",
        "caching",
        "pdf_export",
        "email_notifications",
        "payment_integration",
        "analytics",
        "admin_dashboard",
        "api_keys",
        "organizations",
        "templates",
        "webhooks",
        "competitive_intel",
        "report_builder",
    ]}


app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
