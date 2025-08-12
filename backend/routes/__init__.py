"""
Route definitions for AI CareBot.

This module provides FastAPI route definitions that connect
HTTP endpoints to controller methods.
"""

from .health_routes import health_router
from .pdf_routes import pdf_router
from .query_routes import query_router

__all__ = [
    "health_router",
    "pdf_router",
    "query_router"
]
