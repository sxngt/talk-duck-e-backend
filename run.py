#!/usr/bin/env python3
"""
Development Server Runner
Quick start script for development
"""
import uvicorn
from app.core.config import settings

if __name__ == "__main__":
    print("=" * 60)
    print(f"🚀 Starting {settings.app_name}")
    print(f"📍 http://{settings.api_host}:{settings.api_port}")
    print(f"📚 Docs: http://localhost:{settings.api_port}/docs")
    print("=" * 60)

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        log_level=settings.log_level.lower(),
    )
