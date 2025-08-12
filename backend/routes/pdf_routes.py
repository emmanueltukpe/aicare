"""
PDF processing routes for AI CareBot.

This module defines FastAPI routes for PDF upload,
processing, and management endpoints.
"""

from fastapi import APIRouter, UploadFile, File, Depends, Path
from typing import Dict, Any

from models.pdf import PDFUploadResponse
from controllers.pdf_controller import PDFController
from services.pdf_service import PDFService
from services.text_service import TextService
from repositories.pdf_repository import PDFRepository
from repositories.chunk_repository import ChunkRepository
from config import get_settings, Settings

# Create router
pdf_router = APIRouter()


def get_pdf_controller(settings: Settings = Depends(get_settings)) -> PDFController:
    """
    Dependency injection for PDF controller.
    
    Args:
        settings: Application settings
        
    Returns:
        PDFController: PDF controller instance
    """
    # Create repositories
    pdf_repository = PDFRepository(str(settings.pdf_dir))
    chunk_repository = ChunkRepository(str(settings.chunks_dir))
    
    # Create services
    pdf_service = PDFService(pdf_repository)
    text_service = TextService(chunk_repository)
    
    # Create controller
    return PDFController(pdf_service, text_service, settings)


@pdf_router.post("/upload", tags=["Documents"])
async def upload_document(
    file: UploadFile = File(...),
    controller: PDFController = Depends(get_pdf_controller)
) -> Dict[str, Any]:
    """
    Upload PDF documents (legacy endpoint for backward compatibility).
    
    This endpoint provides backward compatibility with the original
    upload functionality while using the new architecture.
    
    Args:
        file: Uploaded PDF file
        
    Returns:
        Dict[str, Any]: Upload status and metadata
        
    Raises:
        HTTPException: If upload or processing fails
    """
    return await controller.upload_pdf_legacy(file)


@pdf_router.post("/upload-pdf", response_model=PDFUploadResponse, tags=["Documents"])
async def upload_pdf_document(
    file: UploadFile = File(...),
    controller: PDFController = Depends(get_pdf_controller)
) -> PDFUploadResponse:
    """
    Upload and process PDF documents with comprehensive text extraction and chunking.
    
    This endpoint handles PDF file uploads, validates the files, extracts text,
    creates chunks for RAG processing, and saves the processed data.
    
    Features:
    - File validation (type, size, format)
    - PDF content validation (encryption, pages, text)
    - Text extraction with page markers
    - Intelligent text chunking with overlap
    - Metadata preservation and storage
    - Comprehensive error handling
    
    Args:
        file: Uploaded PDF file (max size configured in settings)
        
    Returns:
        PDFUploadResponse: Detailed processing results including:
        - Upload status and messages
        - File metadata (size, pages, etc.)
        - Text processing results (chunks, length)
        - Storage paths and timestamps
        
    Raises:
        HTTPException: 
        - 400: Invalid file format, corrupted PDF, or validation failure
        - 413: File size exceeds maximum limit
        - 422: Missing required fields
        - 500: Internal processing error
    """
    return await controller.upload_and_process_pdf(file)


@pdf_router.get("/pdfs", tags=["Documents"])
async def list_pdf_files(
    controller: PDFController = Depends(get_pdf_controller)
) -> Dict[str, Any]:
    """
    List all stored PDF files with metadata.
    
    This endpoint returns a list of all PDF files currently stored
    in the system along with storage statistics.
    
    Returns:
        Dict[str, Any]: List of PDF files and storage information
        
    Raises:
        HTTPException: If file listing fails
    """
    return controller.list_pdfs()


@pdf_router.get("/pdfs/{filename}", tags=["Documents"])
async def get_pdf_info(
    filename: str = Path(..., description="Name of the PDF file"),
    controller: PDFController = Depends(get_pdf_controller)
) -> Dict[str, Any]:
    """
    Get detailed information about a specific PDF file.
    
    This endpoint returns comprehensive information about a stored
    PDF file including validation results and metadata.
    
    Args:
        filename: Name of the PDF file
        
    Returns:
        Dict[str, Any]: PDF file information and metadata
        
    Raises:
        HTTPException: 
        - 404: PDF file not found
        - 500: Error retrieving PDF information
    """
    return controller.get_pdf_info(filename)
