
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import setup_django
from app.api.v1.endpoints import auth, sessions, rag

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    setup_django()
    logger.info("Django ORM initialized ✓")
    yield
    logger.info("Shutting down GetYourHike...")


app = FastAPI(
    title=settings.APP_NAME,
    description="""
## AI-Powered Interview Preparation Platform

GetYourHike uses **RAG (Retrieval-Augmented Generation)** to generate personalized
interview questions and provide detailed AI feedback on your answers.

### How it works:
1. **Create a session** with your target job description
2. **RAG pipeline** retrieves relevant knowledge from our vector database
3. **LLM generates** tailored questions using retrieved context
4. **Submit answers** and receive AI-powered feedback with scores
5. **Review your report** with strengths, improvements, and sample answers

### Tech Stack:
- **FastAPI** — REST API
- **Django ORM** — Database models & migrations
- **Celery + Redis** — Async task processing
- **ChromaDB** — Vector database for RAG
- **LangChain** — RAG orchestration
- **Groq/OpenAI** — LLM inference
    """,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(sessions.router, prefix="/api/v1")
app.include_router(rag.router, prefix="/api/v1")


@app.get("/", tags=["Health"])
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy", "environment": settings.ENVIRONMENT}