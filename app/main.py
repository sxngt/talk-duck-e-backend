"""
FastAPI Main Application
Entry point for "이래가꼬" Government Support Chatbot API
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
import time

from app.api.routes import router
from app.core.config import settings
from app.core.logging import app_logger, log_api_request, log_api_response


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events
    - Startup: Initialize services, load vector store
    - Shutdown: Cleanup resources
    """
    # Startup
    app_logger.info("=" * 60)
    app_logger.info(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    app_logger.info(f"🌍 Environment: {settings.environment}")
    app_logger.info(f"🤖 Model: {settings.openai_model}")
    app_logger.info("=" * 60)

    # Try to load existing vector store
    from app.services.vector_store import vector_store_service

    try:
        loaded = vector_store_service.load_vectorstore()
        if loaded:
            app_logger.info("✅ Vector store loaded from disk")
        else:
            app_logger.warning(
                "⚠️ Vector store not found. "
                "Call POST /api/v1/initialize to create it."
            )
    except Exception as e:
        app_logger.error(f"❌ Failed to load vector store: {e}")

    yield

    # Shutdown
    app_logger.info("🛑 Shutting down application...")
    app_logger.info("=" * 60)


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="정부 지원사업 안내 챗봇 API - RAG 기반 AI 챗봇",
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)


# ============================================================================
# Middleware Configuration
# ============================================================================

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GZip Compression
app.add_middleware(GZipMiddleware, minimum_size=1000)


# Request Logging Middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Log all incoming requests and responses
    Track request duration and status codes
    """
    start_time = time.time()

    # Log request
    client_ip = request.client.host if request.client else "unknown"
    log_api_request(request.method, request.url.path, client_ip)

    # Process request
    try:
        response = await call_next(request)
    except Exception as e:
        app_logger.error(f"❌ Request failed: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "InternalServerError",
                "message": "An unexpected error occurred",
                "detail": str(e) if settings.debug else None,
            }
        )

    # Log response
    duration = (time.time() - start_time) * 1000
    log_api_response(request.method, request.url.path, response.status_code, duration)

    # Add custom headers
    response.headers["X-Process-Time"] = f"{duration:.2f}ms"
    response.headers["X-API-Version"] = settings.app_version

    return response


# ============================================================================
# Exception Handlers
# ============================================================================

@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 Not Found errors"""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "error": "NotFound",
            "message": f"Endpoint not found: {request.url.path}",
            "detail": "Check API documentation at /docs"
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    """Handle 500 Internal Server errors"""
    app_logger.exception("Internal server error occurred")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "InternalServerError",
            "message": "An unexpected error occurred",
            "detail": str(exc) if settings.debug else None
        }
    )


# ============================================================================
# Route Registration
# ============================================================================

# Include API routes with prefix
app.include_router(router, prefix="/api/v1", tags=["API"])


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint
    Returns API information
    """
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": "정부 지원사업 안내 RAG 챗봇 API",
        "docs": "/docs",
        "health": "/api/v1/health",
        "endpoints": {
            "chat": "POST /api/v1/chat",
            "search": "POST /api/v1/search",
            "initialize": "POST /api/v1/initialize",
            "stats": "GET /api/v1/stats",
        }
    }


# ============================================================================
# Development Server
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        log_level=settings.log_level.lower(),
    )
