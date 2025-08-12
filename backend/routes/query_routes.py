"""
Query processing routes for AI CareBot.

This module defines FastAPI routes for query processing,
RAG operations, and knowledge base search endpoints.
"""

from fastapi import APIRouter, Depends, Query
from typing import Dict, Any

from models.query import QueryRequest, QueryResponse
from controllers.query_controller import QueryController
from services.query_service import QueryService
from repositories.chunk_repository import ChunkRepository
from config import get_settings, Settings

# Create router
query_router = APIRouter()


def get_query_controller(settings: Settings = Depends(get_settings)) -> QueryController:
    """
    Dependency injection for query controller.
    
    Args:
        settings: Application settings
        
    Returns:
        QueryController: Query controller instance
    """
    # Create repository
    chunk_repository = ChunkRepository(str(settings.chunks_dir))
    
    # Create service
    query_service = QueryService(chunk_repository)
    
    # Create controller
    return QueryController(query_service, settings)


@query_router.post("/query", response_model=QueryResponse, tags=["AI"])
async def process_query(
    request: QueryRequest,
    controller: QueryController = Depends(get_query_controller)
) -> QueryResponse:
    """
    Process user query using RAG (Retrieval-Augmented Generation) capabilities.
    
    This endpoint processes natural language queries by:
    1. Validating the input query
    2. Searching the knowledge base for relevant content
    3. Generating contextual responses based on retrieved information
    4. Providing confidence scores and source citations
    
    Features:
    - Natural language query processing
    - Knowledge base search and retrieval
    - Context-aware response generation
    - Confidence scoring and source attribution
    - Query validation and error handling
    
    Args:
        request: Query request containing:
        - query: User question or search term (max 500 characters)
        - context: Optional additional context for the query
        
    Returns:
        QueryResponse: AI-generated response with:
        - response: Generated answer text
        - confidence: Response confidence score (0.0-1.0)
        - sources: List of source documents used
        - timestamp: Response generation time
        
    Raises:
        HTTPException:
        - 400: Invalid query format or validation failure
        - 500: Query processing error
    """
    return controller.process_query(request)


@query_router.get("/query/suggestions", tags=["AI"])
async def get_query_suggestions(
    q: str = Query(..., description="Partial query text for suggestions", min_length=2),
    controller: QueryController = Depends(get_query_controller)
) -> Dict[str, Any]:
    """
    Get query suggestions based on partial input.
    
    This endpoint provides autocomplete-style suggestions to help users
    formulate better queries based on available knowledge base content.
    
    Args:
        q: Partial query text (minimum 2 characters)
        
    Returns:
        Dict[str, Any]: Query suggestions with metadata
        
    Raises:
        HTTPException: If suggestions cannot be generated
    """
    return controller.get_query_suggestions(q)


@query_router.get("/search", tags=["Knowledge Base"])
async def search_knowledge_base(
    q: str = Query(..., description="Search query"),
    max_results: int = Query(10, description="Maximum results to return", ge=1, le=50),
    controller: QueryController = Depends(get_query_controller)
) -> Dict[str, Any]:
    """
    Search the knowledge base for relevant content chunks.
    
    This endpoint provides direct access to the knowledge base search
    functionality, returning raw chunks without response generation.
    
    Args:
        q: Search query text
        max_results: Maximum number of results to return (1-50)
        
    Returns:
        Dict[str, Any]: Search results with chunk content and metadata
        
    Raises:
        HTTPException:
        - 400: Invalid search parameters
        - 500: Search operation failed
    """
    return controller.search_knowledge_base(q, max_results)


@query_router.get("/query/validate", tags=["AI"])
async def validate_query_format(
    q: str = Query(..., description="Query to validate"),
    controller: QueryController = Depends(get_query_controller)
) -> Dict[str, Any]:
    """
    Validate query format and provide improvement suggestions.
    
    This endpoint helps users understand query requirements and
    provides suggestions for better query formulation.
    
    Args:
        q: Query text to validate
        
    Returns:
        Dict[str, Any]: Validation results and suggestions
    """
    return controller.validate_query_format(q)


@query_router.get("/query/stats", tags=["AI"])
async def get_query_statistics(
    controller: QueryController = Depends(get_query_controller)
) -> Dict[str, Any]:
    """
    Get query processing statistics and system metrics.
    
    This endpoint provides insights into query processing performance,
    success rates, and system usage patterns.
    
    Returns:
        Dict[str, Any]: Query processing statistics
        
    Raises:
        HTTPException: If statistics cannot be retrieved
    """
    return controller.get_query_stats()


@query_router.get("/sources", tags=["Knowledge Base"])
async def get_available_sources(
    controller: QueryController = Depends(get_query_controller)
) -> Dict[str, Any]:
    """
    Get information about available knowledge base sources.
    
    This endpoint returns metadata about the documents and sources
    currently available in the knowledge base.
    
    Returns:
        Dict[str, Any]: Available sources information
        
    Raises:
        HTTPException: If source information cannot be retrieved
    """
    return controller.get_available_sources()
