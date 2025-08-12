# Migration Guide: Legacy to Refactored Architecture

This guide explains how to migrate from the legacy AI CareBot implementation to the new layered architecture.

## Overview of Changes

The refactoring transformed a monolithic application into a clean, layered architecture following software engineering best practices.

### Before (Legacy)
```
ai-carebot/backend/
├── app.py          # All functionality mixed together
├── utils.py        # PDF processing, text chunking, file operations
├── config.py       # Configuration
└── requirements.txt
```

### After (Refactored)
```
ai-carebot/backend/
├── app_new.py                    # Clean FastAPI application
├── utils.py                      # Pure utility functions only
├── config.py                     # Enhanced configuration
├── controllers/                  # HTTP request/response handling
│   ├── health_controller.py
│   ├── pdf_controller.py
│   └── query_controller.py
├── services/                     # Business logic
│   ├── pdf_service.py
│   ├── text_service.py
│   └── query_service.py
├── repositories/                 # Data access layer
│   ├── file_repository.py
│   ├── pdf_repository.py
│   └── chunk_repository.py
├── models/                       # Pydantic models
│   ├── health.py
│   ├── pdf.py
│   ├── query.py
│   └── general.py
├── routes/                       # FastAPI route definitions
│   ├── health_routes.py
│   ├── pdf_routes.py
│   └── query_routes.py
└── exceptions/                   # Custom exception classes
    ├── base.py
    ├── pdf.py
    └── file.py
```

## Migration Steps

### Step 1: Backup Current Implementation
```bash
# Create backup of current implementation
cp app.py app_legacy.py
cp utils.py utils_legacy.py
```

### Step 2: Switch to New Application
```bash
# Use the new application
python app_new.py

# Or update your deployment to use app_new:app instead of app:app
```

### Step 3: Update Import Statements
If you have external code importing from the old modules:

**Old imports:**
```python
from app import app
from utils import extract_text_from_pdf, chunk_text
```

**New imports:**
```python
from app_new import app
from services.pdf_service import PDFService
from services.text_service import TextService
```

### Step 4: Update Tests
**Old test structure:**
```python
from app import app
from utils import sanitize_filename
```

**New test structure:**
```python
from app_new import app
from utils import sanitize_filename  # Still available for pure utilities
from services.pdf_service import PDFService
from controllers.pdf_controller import PDFController
```

## API Compatibility

### Endpoints Remain the Same
All existing API endpoints work exactly the same:

- `GET /` - Welcome message
- `GET /health` - Health check
- `POST /query` - Process queries
- `POST /upload` - Legacy upload (backward compatible)
- `POST /upload-pdf` - Enhanced upload with processing

### Response Formats Unchanged
All response formats remain identical to ensure backward compatibility.

### New Endpoints Added
- `GET /health/detailed` - Detailed health information
- `GET /health/dependencies` - Dependency status
- `GET /system-info` - System information
- `GET /pdfs` - List stored PDF files
- `GET /pdfs/{filename}` - Get PDF information
- `GET /query/suggestions` - Query suggestions
- `GET /search` - Search knowledge base
- `GET /sources` - Available sources

## Code Organization Benefits

### Before: Monolithic Structure
```python
# app.py - Everything mixed together
@app.post("/upload-pdf")
async def upload_pdf_document(file: UploadFile = File(...)):
    # File validation logic
    # PDF processing logic
    # Text extraction logic
    # Chunking logic
    # Storage logic
    # Response formatting
    # Error handling
    pass
```

### After: Layered Architecture
```python
# routes/pdf_routes.py - Route definition only
@pdf_router.post("/upload-pdf", response_model=PDFUploadResponse)
async def upload_pdf_document(
    file: UploadFile = File(...),
    controller: PDFController = Depends(get_pdf_controller)
) -> PDFUploadResponse:
    return await controller.upload_and_process_pdf(file)

# controllers/pdf_controller.py - HTTP handling
class PDFController:
    async def upload_and_process_pdf(self, file: UploadFile) -> PDFUploadResponse:
        # HTTP-specific validation and error handling
        # Coordinate between services
        # Format HTTP responses

# services/pdf_service.py - Business logic
class PDFService:
    def extract_text_from_pdf(self, file_path: str) -> str:
        # Pure PDF processing logic

# repositories/pdf_repository.py - Data access
class PDFRepository:
    def save_pdf(self, filename: str, content: bytes) -> str:
        # File system operations
```

## Testing Improvements

### Before: Difficult to Test
```python
# Hard to test because everything is mixed together
def test_upload_endpoint():
    # Must mock file system, PDF processing, HTTP handling all together
    pass
```

### After: Easy to Test
```python
# Easy to test each layer independently
def test_pdf_service():
    # Test business logic only
    pdf_service = PDFService(mock_repository)
    result = pdf_service.extract_text_from_pdf("test.pdf")

def test_pdf_controller():
    # Test HTTP handling only
    controller = PDFController(mock_service, mock_text_service, settings)
    response = await controller.upload_and_process_pdf(mock_file)

def test_pdf_repository():
    # Test data access only
    repository = PDFRepository("/tmp/test")
    path = repository.save_pdf("test.pdf", b"content")
```

## Error Handling Improvements

### Before: Generic Exceptions
```python
try:
    # PDF processing
    pass
except Exception as e:
    raise HTTPException(status_code=500, detail="Something went wrong")
```

### After: Specific Exception Hierarchy
```python
try:
    # PDF processing
    pass
except PDFEncryptionError as e:
    raise HTTPException(status_code=400, detail="Cannot process encrypted PDFs")
except PDFCorruptedError as e:
    raise HTTPException(status_code=400, detail="PDF file is corrupted")
except FileNotFoundError as e:
    raise HTTPException(status_code=404, detail="File not found")
```

## Configuration Improvements

### Enhanced Settings
The new architecture includes improved configuration management:

```python
# config.py - Enhanced with new settings
class Settings(BaseSettings):
    # Existing settings preserved
    app_name: str = "AI CareBot"
    max_file_size: int = 10485760
    
    # New settings added
    chunks_dir: Path = Field(default=Path("../data/chunks"))
    max_chunk_size: int = Field(default=512)
    chunk_overlap: int = Field(default=50)
```

## Performance Benefits

### Dependency Injection
- Services are created once and reused
- Better resource management
- Easier to optimize and cache

### Separation of Concerns
- Each layer can be optimized independently
- Better error isolation
- Cleaner logging and monitoring

## Rollback Plan

If you need to rollback to the legacy implementation:

```bash
# Stop new application
# Start legacy application
python app_legacy.py

# Or update deployment configuration
# Change from app_new:app back to app:app
```

## Gradual Migration

You can run both versions simultaneously during migration:

```bash
# Run legacy on port 8000
python app_legacy.py

# Run new version on port 8001
python -c "
from app_new import app
import uvicorn
uvicorn.run(app, host='0.0.0.0', port=8001)
"
```

## Validation Checklist

After migration, verify:

- [ ] All existing API endpoints work
- [ ] Response formats are identical
- [ ] File uploads process correctly
- [ ] Query processing works
- [ ] Health checks pass
- [ ] Error handling is appropriate
- [ ] Logging is working
- [ ] Tests pass

## Support

If you encounter issues during migration:

1. Check the logs for detailed error messages
2. Verify all dependencies are installed
3. Ensure directory permissions are correct
4. Test with the legacy version to isolate issues
5. Review the architecture documentation

## Future Enhancements

The new architecture enables:

- Database integration
- Caching layers
- Message queues
- Microservices decomposition
- Enhanced monitoring
- Better scalability
