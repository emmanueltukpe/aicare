"""
AI CareBot FastAPI Backend Application

This module contains the main FastAPI application for the AI CareBot
customer care agent system with RAG capabilities.
"""

from contextlib import asynccontextmanager
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn

# Import local modules
from config import get_settings, Settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ]
)
logger = logging.getLogger(__name__)


# Pydantic models for request/response
class HealthResponse(BaseModel):
    """Health check response model."""
    status: str = Field(description="Application status")
    timestamp: datetime = Field(description="Current timestamp")
    version: str = Field(description="Application version")
    uptime: Optional[str] = Field(
        default=None, description="Application uptime")


class WelcomeResponse(BaseModel):
    """Welcome message response model."""
    message: str = Field(description="Welcome message")
    version: str = Field(description="Application version")
    endpoints: List[str] = Field(description="Available API endpoints")


class QueryRequest(BaseModel):
    """Query request model."""
    query: str = Field(description="User query", max_length=500)
    context: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional context")


class QueryResponse(BaseModel):
    """Query response model."""
    response: str = Field(description="AI-generated response")
    confidence: float = Field(
        description="Response confidence score", ge=0.0, le=1.0)
    sources: List[str] = Field(description="Source documents used")
    timestamp: datetime = Field(description="Response timestamp")


# Initialize FastAPI application
def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description="AI-powered customer care agent with RAG capabilities",
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json"
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["*"],
    )

    return app


startup_time = datetime.now()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(
        f"Starting {get_settings().app_name} v{get_settings().app_version}")
    logger.info("Application startup completed successfully")
    yield
    logger.info("Application shutdown completed")

app = create_app()
app.router.lifespan_context = lifespan


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error occurred"}
    )


# API Routes
@app.get("/", response_model=WelcomeResponse, tags=["General"])
async def root() -> WelcomeResponse:
    """
    Welcome endpoint with basic application information.

    Returns:
        WelcomeResponse: Welcome message and application info
    """
    settings = get_settings()
    return WelcomeResponse(
        message=f"Welcome to {settings.app_name}! Your AI-powered customer care agent is ready.",
        version=settings.app_version,
        endpoints=[
            "/",
            "/health",
            "/docs",
            "/redoc",
            "/query",
            "/upload"
        ]
    )


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check() -> HealthResponse:
    """
    Health check endpoint for monitoring and load balancers.

    Returns:
        HealthResponse: Current application health status
    """
    settings = get_settings()
    current_time = datetime.now()
    uptime = str(current_time - startup_time)

    return HealthResponse(
        status="healthy",
        timestamp=current_time,
        version=settings.app_version,
        uptime=uptime
    )


@app.post("/query", response_model=QueryResponse, tags=["AI"])
async def process_query(
    request: QueryRequest,
    settings: Settings = Depends(get_settings)
) -> QueryResponse:
    """
    Process user query using RAG capabilities.

    Args:
        request: Query request with user input
        settings: Application settings

    Returns:
        QueryResponse: AI-generated response with metadata

    Raises:
        HTTPException: If query processing fails
    """
    try:
        # TODO: Implement RAG query processing
        # This is a placeholder implementation
        logger.info(f"Processing query: {request.query[:50]}...")

        # Placeholder response
        response = QueryResponse(
            response=f"Thank you for your query: '{request.query}'. This is a placeholder response. RAG implementation coming soon!",
            confidence=0.85,
            sources=["placeholder_document.pdf"],
            timestamp=datetime.now()
        )

        logger.info("Query processed successfully")
        return response

    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process query"
        )


@app.post("/upload", tags=["Documents"])
async def upload_document(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings)
) -> Dict[str, Any]:
    """
    Upload and process PDF documents for the knowledge base.

    Args:
        file: Uploaded PDF file
        settings: Application settings

    Returns:
        Dict: Upload status and metadata

    Raises:
        HTTPException: If upload or processing fails
    """
    try:
        # Validate file name
        if not file.filename or not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are supported"
            )

        # Validate file size (file.size may be None)
        file_size = getattr(file, 'size', None)
        if file_size is None:
            # Try to get size from file.file (SpooledTemporaryFile)
            try:
                file.file.seek(0, 2)  # Seek to end
                file_size = file.file.tell()
                file.file.seek(0)  # Reset pointer
            except Exception:
                file_size = None

        if file_size is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not determine file size"
            )

        if hasattr(settings, 'max_file_size') and file_size > settings.max_file_size:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size exceeds maximum limit of {settings.max_file_size} bytes"
            )

        # TODO: Implement file processing and embedding generation
        logger.info(f"Processing uploaded file: {file.filename}")

        # Placeholder implementation
        return {
            "status": "success",
            "message": f"File '{file.filename}' uploaded successfully",
            "filename": file.filename,
            "size": file_size,
            "timestamp": datetime.now().isoformat(),
            "note": "Document processing and embedding generation will be implemented in the next phase"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload file"
        )


if __name__ == "__main__":
    """Run the application directly."""
    settings = get_settings()
    uvicorn.run(
        "app:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )
