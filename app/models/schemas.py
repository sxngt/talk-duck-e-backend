"""
Pydantic Models for API Request/Response Validation
Type-safe schemas with validation
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator


# ============================================================================
# Chat Models
# ============================================================================

class ChatMessage(BaseModel):
    """Single chat message"""
    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")

    @field_validator("role")
    @classmethod
    def validate_role(cls, v):
        if v not in ["user", "assistant", "system"]:
            raise ValueError("Role must be 'user', 'assistant', or 'system'")
        return v


class ChatRequest(BaseModel):
    """Chat request payload"""
    query: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User question or query"
    )
    conversation_history: Optional[List[ChatMessage]] = Field(
        default=None,
        description="Previous conversation messages"
    )
    top_k: Optional[int] = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of documents to retrieve"
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("Query cannot be empty")
        return v


class DocumentSource(BaseModel):
    """Document source information"""
    source: str = Field(..., description="Source document name")
    chunk_id: int = Field(..., description="Chunk identifier")
    content_preview: str = Field(..., description="Content preview (first 200 chars)")


class ChatResponse(BaseModel):
    """Chat response with sources and metadata"""
    response: str = Field(..., description="Generated response text")
    sources: List[DocumentSource] = Field(
        default_factory=list,
        description="Retrieved document sources"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata (tokens, duration, etc.)"
    )


# ============================================================================
# Search Models
# ============================================================================

class SearchRequest(BaseModel):
    """Document search request"""
    query: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Search query"
    )
    top_k: Optional[int] = Field(
        default=10,
        ge=1,
        le=50,
        description="Number of results to return"
    )
    score_threshold: Optional[float] = Field(
        default=0.7,
        ge=0.0,
        le=1.0,
        description="Minimum similarity score (0-1)"
    )


class SearchResult(BaseModel):
    """Single search result"""
    content: str = Field(..., description="Document content")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Document metadata"
    )
    score: Optional[float] = Field(
        default=None,
        description="Similarity score"
    )


class SearchResponse(BaseModel):
    """Search results response"""
    results: List[SearchResult] = Field(
        default_factory=list,
        description="Search results"
    )
    total: int = Field(..., description="Total number of results")
    query: str = Field(..., description="Original query")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Search metadata"
    )


# ============================================================================
# System Models
# ============================================================================

class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    environment: str = Field(..., description="Environment (dev/prod)")
    vector_store: Dict[str, Any] = Field(
        default_factory=dict,
        description="Vector store status"
    )


class InitializeRequest(BaseModel):
    """Vector store initialization request"""
    force_rebuild: bool = Field(
        default=False,
        description="Force rebuild even if store exists"
    )


class InitializeResponse(BaseModel):
    """Initialization response"""
    success: bool = Field(..., description="Initialization success status")
    message: str = Field(..., description="Status message")
    stats: Dict[str, Any] = Field(
        default_factory=dict,
        description="Vector store statistics"
    )


class ErrorResponse(BaseModel):
    """Error response"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    detail: Optional[str] = Field(
        default=None,
        description="Additional error details"
    )
