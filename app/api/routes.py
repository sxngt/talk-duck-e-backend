"""
FastAPI Routes
RESTful API endpoints for chatbot and document search
"""
from pathlib import Path
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from app.models.schemas import (
    ChatRequest, ChatResponse,
    SearchRequest, SearchResponse, SearchResult,
    HealthResponse,
    InitializeRequest, InitializeResponse,
    ErrorResponse,
)
from app.services.chatbot import chatbot_service
from app.services.vector_store import vector_store_service
from app.services.pdf_processor import pdf_processor
from app.core.config import settings
from app.core.logging import app_logger

router = APIRouter()


# ============================================================================
# Health & System Endpoints
# ============================================================================

@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Check service health and vector store status"
)
async def health_check():
    """
    Health check endpoint
    Returns service status and vector store information
    """
    try:
        vector_stats = vector_store_service.get_stats()

        return HealthResponse(
            status="healthy",
            version=settings.app_version,
            environment=settings.environment,
            vector_store=vector_stats,
        )

    except Exception as e:
        app_logger.error(f"❌ Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service unhealthy"
        )


@router.post(
    "/initialize",
    response_model=InitializeResponse,
    summary="Initialize Vector Store",
    description="Process PDFs and initialize vector store"
)
async def initialize_vector_store(request: InitializeRequest):
    """
    Initialize or rebuild vector store
    - Processes all PDFs in data/pdfs directory
    - Creates embeddings
    - Persists to ChromaDB
    """
    try:
        # Check if already initialized
        if not request.force_rebuild:
            loaded = vector_store_service.load_vectorstore()
            if loaded:
                stats = vector_store_service.get_stats()
                return InitializeResponse(
                    success=True,
                    message="Vector store already initialized (use force_rebuild=true to rebuild)",
                    stats=stats,
                )

        # Process PDFs
        pdf_dir = Path(settings.pdf_directory)
        if not pdf_dir.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"PDF directory not found: {pdf_dir}"
            )

        app_logger.info(f"🔄 Processing PDFs from {pdf_dir}")
        documents = pdf_processor.process_directory(pdf_dir)

        if not documents:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No documents found to process"
            )

        # Initialize vector store
        vector_store_service.initialize_vectorstore(documents)

        # Get stats
        stats = vector_store_service.get_stats()
        doc_stats = pdf_processor.get_document_stats(documents)

        return InitializeResponse(
            success=True,
            message=f"Vector store initialized with {len(documents)} document chunks",
            stats={
                **stats,
                "document_stats": doc_stats,
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"❌ Initialization failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Initialization failed: {str(e)}"
        )


# ============================================================================
# Chat Endpoints
# ============================================================================

@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Chat with Bot",
    description="Send a query and get AI-powered response based on government support documents"
)
async def chat(request: ChatRequest):
    """
    Chat endpoint with RAG pipeline
    1. Retrieves relevant documents
    2. Generates context-aware response
    3. Returns response with sources
    """
    try:
        # Check vector store
        if not vector_store_service.vectorstore:
            loaded = vector_store_service.load_vectorstore()
            if not loaded:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Vector store not initialized. Call /initialize first."
                )

        # Convert conversation history to dict format
        conversation_history = None
        if request.conversation_history:
            conversation_history = [
                {"role": msg.role, "content": msg.content}
                for msg in request.conversation_history
            ]

        # Generate response
        result = await chatbot_service.get_response(
            query=request.query,
            conversation_history=conversation_history,
            top_k=request.top_k,
        )

        return ChatResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"❌ Chat request failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat processing failed: {str(e)}"
        )


# ============================================================================
# Search Endpoints
# ============================================================================

@router.post(
    "/search",
    response_model=SearchResponse,
    summary="Search Documents",
    description="Semantic search across government support documents"
)
async def search_documents(request: SearchRequest):
    """
    Document search endpoint
    Performs semantic similarity search and returns ranked results
    """
    try:
        # Check vector store
        if not vector_store_service.vectorstore:
            loaded = vector_store_service.load_vectorstore()
            if not loaded:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Vector store not initialized. Call /initialize first."
                )

        # Search documents
        documents = vector_store_service.similarity_search(
            query=request.query,
            k=request.top_k,
            score_threshold=request.score_threshold,
        )

        # Format results
        results = [
            SearchResult(
                content=doc.page_content,
                metadata=doc.metadata,
                score=None,  # TODO: Include actual scores
            )
            for doc in documents
        ]

        return SearchResponse(
            results=results,
            total=len(results),
            query=request.query,
            metadata={
                "top_k": request.top_k,
                "score_threshold": request.score_threshold,
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"❌ Search request failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )


# ============================================================================
# Statistics Endpoints
# ============================================================================

@router.get(
    "/stats",
    summary="Get Statistics",
    description="Get vector store and document statistics"
)
async def get_statistics():
    """
    Get system statistics
    Returns vector store info and document counts
    """
    try:
        stats = vector_store_service.get_stats()
        return JSONResponse(content=stats)

    except Exception as e:
        app_logger.error(f"❌ Stats request failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )
