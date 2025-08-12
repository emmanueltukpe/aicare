"""
Query processing models for AI CareBot.

This module defines Pydantic models for query processing
requests and responses in the RAG system.
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field, ConfigDict
from typing import Annotated


class QueryRequest(BaseModel):
    """
    Query request model.

    This model represents a user query request to the AI system,
    including the query text and optional context information.

    Attributes:
        query: User query text (limited to 500 characters)
        context: Optional additional context for the query
    """

    query: Annotated[str, Field(
        description="User query text", min_length=1, max_length=500)]
    context: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional context for the query"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "How can I reset my password?",
                "context": {
                    "user_id": "12345",
                    "session_id": "abc-def-ghi",
                    "previous_queries": ["login issues"]
                }
            }
        }
    )


class QueryResponse(BaseModel):
    """
    Query response model.

    This model represents the AI system's response to a user query,
    including the generated response, confidence score, and source information.

    Attributes:
        response: AI-generated response text
        confidence: Confidence score between 0.0 and 1.0
        sources: List of source documents used for the response
        timestamp: Response generation timestamp
    """

    response: str = Field(
        description="AI-generated response"
    )
    confidence: Annotated[float, Field(
        description="Response confidence score", ge=0.0, le=1.0)]
    sources: List[str] = Field(
        description="Source documents used for the response"
    )
    timestamp: datetime = Field(
        description="Response generation timestamp"
    )

    model_config = ConfigDict(
        json_encoders={
            datetime: lambda v: v.isoformat()
        },
        json_schema_extra={
            "example": {
                "response": "To reset your password, go to the login page and click 'Forgot Password'. You'll receive an email with reset instructions.",
                "confidence": 0.85,
                "sources": ["user_manual.pdf", "faq_document.pdf"],
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }
    )


class QueryContext(BaseModel):
    """
    Query context model for internal processing.

    This model represents the internal context used during
    query processing, including retrieved chunks and metadata.

    Attributes:
        retrieved_chunks: Text chunks retrieved from the knowledge base
        chunk_scores: Similarity scores for each retrieved chunk
        processing_time: Time taken to process the query
        model_used: Name of the model used for processing
    """

    retrieved_chunks: List[str] = Field(
        description="Retrieved text chunks from knowledge base"
    )
    chunk_scores: List[float] = Field(
        description="Similarity scores for retrieved chunks"
    )
    processing_time: float = Field(
        description="Query processing time in seconds"
    )
    model_used: str = Field(
        description="Name of the model used for processing"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "retrieved_chunks": [
                    "To reset your password, navigate to the login page...",
                    "For account security, we recommend using strong passwords..."
                ],
                "chunk_scores": [0.92, 0.78],
                "processing_time": 1.23,
                "model_used": "sentence-transformers/all-MiniLM-L6-v2"
            }
        }
    )
