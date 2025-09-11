"""
FastAPI Application Entry Point with Logging and Templates.
"""

from routers import setup_router
from database.connection import init_database, engine
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from config.settings import settings
from routers.user_router import router as user_router
from logging_config import setup_logging
import logging

# Initialize logging
setup_logging()
logger = logging.getLogger(__name__)

# Templates directory
templates = Jinja2Templates(directory="templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan event handler.
    """
    # Startup logic
    logger.info(f"🚀 Starting {settings.app_name} v{settings.app_version}")

    # Try to init database
    try:
        if not init_database():
            logger.warning("⚠️ Database not configured. Please visit /setup-database")
        else:
            logger.info("✅ Database connection established and tables created!")
    except Exception as e:
        logger.error(f"⚠️ Database initialization failed: {e}", exc_info=True)
        logger.warning("📝 Application will continue with limited functionality")

    logger.info("📋 Available endpoints:")
    logger.info("   • GET  /              - Root redirect to login/setup")
    logger.info("   • GET  /health        - Detailed health check")
    logger.info("   • GET  /dashboard     - Main dashboard")
    logger.info("   • GET  /docs          - Swagger UI documentation")
    logger.info("   • GET  /redoc         - ReDoc documentation")
    logger.info("   • User API endpoints at /api/v1/users/")

    yield

    # Shutdown logic
    logger.info("🛑 Shutting down application...")


# Create FastAPI instance
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A clean, multi-layered FastAPI application with PostgreSQL integration",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(user_router, prefix="/api/v1")
app.include_router(setup_router.router)   # 📌 اضافه شد


# Health check endpoints
@app.get("/", tags=["root"])
async def root():
    logger.info("Root endpoint called")
    if not engine:
        # اگر دیتابیس کانفیگ نشده بود کاربر رو به صفحه setup بفرست
        return RedirectResponse(url="/setup-database")
    return RedirectResponse(url="/login")


@app.get("/health", tags=["health"])
async def health_check():
    logger.info("Health check endpoint called")
    try:
        db_status = "connected" if engine else "not connected"
    except Exception as e:
        logger.error(f"Database status check failed: {e}", exc_info=True)
        db_status = "connection error"

    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": settings.app_version,
        "database_status": db_status,
    }


# Dashboard route
@app.get("/dashboard", response_class=HTMLResponse, tags=["dashboard"])
async def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "app_name": settings.app_name
    })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info",
    )
