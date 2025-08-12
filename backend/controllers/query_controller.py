"""
Query processing controller for AI CareBot.

This module provides HTTP request/response handling for query
processing and RAG operations.
"""

from typing import Dict, Any
import logging

from fastapi import HTTPException, status

from models.query import QueryRequest, QueryResponse
from services.query_service import QueryService
from config import Settings
from exceptions.base import ValidationError

logger = logging.getLogger(__name__)


class QueryController:
    """
    Controller class for query processing operations.

    This class handles HTTP requests for query processing,
    RAG operations, and response generation.

    Attributes:
        query_service: Service for query processing
        settings: Application settings
    """

    def __init__(self, query_service: QueryService, settings: Settings):
        """
        Initialize the query controller.

        Args:
            query_service: Service for query processing
            settings: Application settings
        """
        self.query_service = query_service
        self.settings = settings
        logger.debug("Initialized query controller")

    def process_query(self, request: QueryRequest) -> QueryResponse:
        """
        Process a user query and generate a response.

        Args:
            request: Query request with user input

        Returns:
            QueryResponse: AI-generated response with metadata

        Raises:
            HTTPException: If query processing fails
        """
        try:
            logger.info("Processing query: %s...", request.query[:50])

            # Process query using service
            response = self.query_service.process_query(
                query=request.query,
                context=request.context,
                max_query_length=self.settings.max_query_length
            )

            logger.info("Query processed successfully")
            return response

        except ValidationError as e:
            logger.warning("Query validation error: %s", e)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=e.message
            )
        except Exception as e:
            logger.error("Error processing query: %s", e)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to process query"
            )

    def get_query_suggestions(self, partial_query: str) -> Dict[str, Any]:
        """
        Get query suggestions based on partial input.

        Args:
            partial_query: Partial query text

        Returns:
            Dict[str, Any]: Query suggestions

        Raises:
            HTTPException: If suggestions cannot be generated
        """
        try:
            if not partial_query or len(partial_query.strip()) < 2:
                return {
                    "suggestions": [],
                    "message": "Please enter at least 2 characters for suggestions"
                }

            suggestions = self.query_service.get_query_suggestions(
                partial_query)

            return {
                "suggestions": suggestions,
                "count": len(suggestions),
                "partial_query": partial_query
            }

        except Exception as e:
            logger.error("Error generating query suggestions: %s", e)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate query suggestions"
            )

    def search_knowledge_base(
        self,
        query: str,
        max_results: int = 10
    ) -> Dict[str, Any]:
        """
        Search the knowledge base for relevant chunks.

        Args:
            query: Search query
            max_results: Maximum number of results to return

        Returns:
            Dict[str, Any]: Search results with metadata

        Raises:
            HTTPException: If search fails
        """
        try:
            if not query or not query.strip():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Search query cannot be empty"
                )

            if len(query) > self.settings.max_query_length:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Query exceeds maximum length of {self.settings.max_query_length} characters"
                )

            # Validate max_results parameter
            if max_results < 1 or max_results > 50:
                max_results = min(max(max_results, 1), 50)

            # Search using query service
            results = self.query_service.search_relevant_chunks(
                query=query,
                max_chunks=max_results
            )

            return {
                "query": query,
                "results": results,
                "count": len(results),
                "max_results": max_results
            }

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error searching knowledge base: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to search knowledge base"
            )

    def get_query_stats(self) -> Dict[str, Any]:
        """
        Get query processing statistics.

        Returns:
            Dict[str, Any]: Query processing statistics

        Raises:
            HTTPException: If stats cannot be retrieved
        """
        try:
            stats = self.query_service.get_query_history_stats()

            # Add additional controller-level stats
            stats.update({
                "controller_info": {
                    "max_query_length": self.settings.max_query_length,
                    "service_status": "active"
                }
            })

            return stats

        except Exception as e:
            logger.error(f"Error getting query stats: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve query statistics"
            )

    def validate_query_format(self, query: str) -> Dict[str, Any]:
        """
        Validate query format and provide feedback.

        Args:
            query: Query to validate
        Returns:
            Dict[str, Any]: Validation results
        """
        validation_result: Dict[str, Any] = {
            "is_valid": True,
            "issues": [],
            "suggestions": [],
            "query_info": {
                "length": len(query),
                "word_count": len(query.split()) if query else 0,
                "max_length": self.settings.max_query_length
            }
        }
        try:
            # Use service validation
            self.query_service.validate_query(
                query, self.settings.max_query_length)
        except ValidationError as e:
            validation_result["is_valid"] = False
            validation_result["issues"].append(e.message)
            # Add suggestions based on the error
            if "empty" in e.message.lower():
                validation_result["suggestions"].append(
                    "Please enter a question or search term")
            elif "length" in e.message.lower():
                validation_result["suggestions"].append(
                    f"Please shorten your query to under {self.settings.max_query_length} characters")
        # Add general suggestions for improvement
        if validation_result["is_valid"]:
            word_count = validation_result["query_info"]["word_count"]
            if word_count < 3:
                validation_result["suggestions"].append(
                    "Consider adding more specific terms for better results")
            elif word_count > 20:
                validation_result["suggestions"].append(
                    "Consider making your query more concise")
        return validation_result

    def get_available_sources(self) -> Dict[str, Any]:
        """
        Get information about available knowledge sources.
        Returns:
            Dict[str, Any]: Available sources information
        """
        try:
            # This would typically query the chunk repository for available sources
            # For now, return placeholder information
            sources_info: Dict[str, Any] = {
                "total_sources": 0,
                "sources": [],
                "last_updated": None,
                "status": "No sources available yet"
            }
            # In a full implementation, you would:
            # 1. Query chunk repository for all chunk files
            # 2. Extract source information from metadata
            # 3. Aggregate statistics about available sources
            return sources_info
        except Exception as e:
            logger.error(f"Error getting available sources: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve source information"
            )
