"""
CookingPlanner FastAPI application entry point.
"""
import logging

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.logging_config import configure_logging
from app.routers import auth, meal_plan

# ── Bootstrap ─────────────────────────────────────────────────────────────────
settings = get_settings()
configure_logging(debug=settings.DEBUG)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Global error handler ──────────────────────────────────────────────────────
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred. Please try again."},
    )


# ── Database setup ────────────────────────────────────────────────────────────
@app.on_event("startup")
async def on_startup():
    logger.info("Starting %s …", settings.APP_NAME)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables verified / created.")


@app.on_event("shutdown")
async def on_shutdown():
    await engine.dispose()
    logger.info("%s shutdown complete.", settings.APP_NAME)


# ── Routes ────────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(meal_plan.router)


@app.get("/health", tags=["infra"], summary="Liveness check")
async def health():
    return {"status": "ok", "service": settings.APP_NAME}
