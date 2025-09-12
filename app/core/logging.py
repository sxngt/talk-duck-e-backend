"""
Advanced Logging System
Loguru 기반 구조화된 로깅 with rotation, retention
"""
import sys
from pathlib import Path
from loguru import logger
from app.core.config import settings


def setup_logging():
    """
    Configure Loguru logger with:
    - Console output with color coding
    - File rotation (10 MB)
    - Retention (30 days)
    - Structured JSON format for production
    """

    # Remove default handler
    logger.remove()

    # Console Handler (Development)
    if settings.debug:
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
                   "<level>{level: <8}</level> | "
                   "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
                   "<level>{message}</level>",
            level=settings.log_level,
            colorize=True,
        )

    # File Handler (Always enabled)
    log_path = Path(settings.log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger.add(
        log_path,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
        level=settings.log_level,
        rotation="10 MB",  # Rotate when file reaches 10MB
        retention="30 days",  # Keep logs for 30 days
        compression="zip",  # Compress rotated logs
        enqueue=True,  # Thread-safe logging
        backtrace=True,  # Full traceback on errors
        diagnose=True,  # Extra debugging info
    )

    # JSON Handler (Production)
    if settings.is_production:
        logger.add(
            log_path.with_suffix(".json"),
            format="{message}",
            level="INFO",
            serialize=True,  # JSON format
            rotation="100 MB",
            retention="90 days",
            compression="zip",
            enqueue=True,
        )

    logger.info(f"🔧 Logging configured: {settings.log_level}")
    logger.info(f"📁 Log file: {log_path}")

    return logger


# Initialize logger on module import
app_logger = setup_logging()


# Convenience functions
def log_api_request(method: str, path: str, client_ip: str):
    """Log incoming API request"""
    app_logger.info(f"📥 {method} {path} from {client_ip}")


def log_api_response(method: str, path: str, status_code: int, duration_ms: float):
    """Log API response with timing"""
    level = "INFO" if status_code < 400 else "WARNING" if status_code < 500 else "ERROR"
    app_logger.log(
        level,
        f"📤 {method} {path} → {status_code} ({duration_ms:.2f}ms)"
    )


def log_rag_retrieval(query: str, num_results: int, duration_ms: float):
    """Log RAG retrieval operation"""
    app_logger.info(
        f"🔍 RAG Query: '{query[:50]}...' → {num_results} docs ({duration_ms:.2f}ms)"
    )


def log_llm_call(model: str, prompt_tokens: int, completion_tokens: int, duration_ms: float):
    """Log LLM API call"""
    total_tokens = prompt_tokens + completion_tokens
    app_logger.info(
        f"🤖 LLM Call: {model} | "
        f"Tokens: {prompt_tokens}+{completion_tokens}={total_tokens} | "
        f"Time: {duration_ms:.2f}ms"
    )


def log_error(error: Exception, context: str = ""):
    """Log error with full traceback"""
    app_logger.exception(f"❌ Error in {context}: {str(error)}")
