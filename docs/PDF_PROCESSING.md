# PDF Processing Documentation

This document describes the PDF processing functionality implemented in AI CareBot for document upload, text extraction, and chunking for RAG (Retrieval-Augmented Generation) processing.

## Overview

The PDF processing system allows users to upload PDF documents which are then:
1. Validated for format and content
2. Text extracted using PyPDF2
3. Split into chunks for RAG processing
4. Saved to the knowledge base for future queries

## API Endpoint

### POST /upload-pdf

Upload and process PDF documents with comprehensive validation and text extraction.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: PDF file in `file` field

**Response:**
```json
{
  "status": "success",
  "message": "PDF 'document.pdf' processed successfully",
  "filename": "document.pdf",
  "sanitized_filename": "document.pdf",
  "file_size": 1048576,
  "num_pages": 10,
  "text_length": 5432,
  "num_chunks": 8,
  "chunks_file": "/path/to/chunks/document_chunks.json",
  "timestamp": "2024-01-15T10:30:00"
}
```

## Usage Examples

### Using curl

```bash
# Upload a PDF document
curl -X POST "http://localhost:8000/upload-pdf" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@/path/to/your/document.pdf"
```

### Using Python requests

```python
import requests

url = "http://localhost:8000/upload-pdf"
files = {"file": ("document.pdf", open("document.pdf", "rb"), "application/pdf")}

response = requests.post(url, files=files)
print(response.json())
```

### Using JavaScript/Fetch

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:8000/upload-pdf', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => console.log(data));
```

## Validation Rules

### File Validation
- **File Extension**: Must be `.pdf`
- **MIME Type**: Must be `application/pdf` or `application/x-pdf`
- **File Size**: Must not exceed configured maximum (default: 10MB)
- **File Content**: Must not be empty

### PDF Validation
- **Encryption**: Encrypted PDFs are not supported
- **Pages**: Must contain at least one page
- **Text Content**: Must contain extractable text (image-only PDFs not supported)

## Text Processing

### Text Extraction
- Uses PyPDF2 library for text extraction
- Processes each page individually
- Handles extraction errors gracefully
- Preserves page structure with page markers

### Text Chunking
- **Default Chunk Size**: 512 words (configurable via `MAX_CHUNK_SIZE`)
- **Overlap**: 50 words between chunks (configurable via `CHUNK_OVERLAP`)
- **Algorithm**: Word-based splitting with overlap preservation
- **Output**: List of text strings ready for embedding generation

## File Storage

### Directory Structure
```
data/
├── pdfs/           # Original PDF files
├── chunks/         # JSON files with text chunks
└── embeddings/     # Vector embeddings (future)
```

### Filename Sanitization
- Removes path traversal attempts (`../`, etc.)
- Replaces invalid characters with underscores
- Ensures `.pdf` extension
- Generates unique names for empty filenames

## Error Handling

### HTTP Status Codes
- `200`: Success - PDF processed successfully
- `400`: Bad Request - Invalid file, format, or content
- `413`: Payload Too Large - File exceeds size limit
- `422`: Unprocessable Entity - Missing required fields
- `500`: Internal Server Error - Processing failure

### Common Error Messages
- `"Only PDF files are supported"` - Invalid file extension
- `"Invalid file type. Only PDF files are supported"` - Invalid MIME type
- `"File is empty"` - Zero-byte file uploaded
- `"File size exceeds maximum limit"` - File too large
- `"Invalid PDF file: PDF is encrypted"` - Encrypted PDF
- `"PDF contains no extractable text"` - Image-only PDF
- `"No text chunks could be created"` - Processing failure

## Configuration

### Environment Variables
```env
# File size limit (bytes)
MAX_FILE_SIZE=10485760  # 10MB

# Text chunking settings
MAX_CHUNK_SIZE=512      # Words per chunk
CHUNK_OVERLAP=50        # Overlap between chunks

# Storage directories
PDF_DIR=../data/pdfs
CHUNKS_DIR=../data/chunks
```

## Testing

### Running Tests
```bash
# Run all PDF processing tests
pytest tests/unit/test_pdf.py -v

# Run with coverage
pytest tests/unit/test_pdf.py --cov=backend/utils --cov=backend/app

# Run specific test class
pytest tests/unit/test_pdf.py::TestPDFUploadEndpoint -v
```

### Test Coverage
- Filename sanitization
- Text extraction and chunking
- File validation
- Error handling scenarios
- API endpoint functionality
- Mock-based testing for file operations

## Integration with RAG System

The processed chunks are saved in JSON format and ready for:
1. **Embedding Generation**: Convert text chunks to vector embeddings
2. **Vector Storage**: Store embeddings in FAISS index
3. **Similarity Search**: Find relevant chunks for user queries
4. **Response Generation**: Use retrieved chunks as context for LLM

## Performance Considerations

### Optimization Tips
- **File Size**: Keep PDFs under 10MB for optimal processing
- **Text Quality**: Use text-based PDFs rather than scanned images
- **Chunk Size**: Balance between context preservation and processing speed
- **Concurrent Uploads**: System handles one upload at a time per request

### Monitoring
- Processing time logged for each upload
- File size and page count tracked
- Error rates monitored via application logs
- Temporary file cleanup ensures no disk space leaks

## Security Considerations

### File Security
- Filename sanitization prevents directory traversal
- File type validation prevents malicious uploads
- Temporary file cleanup prevents disk space attacks
- Size limits prevent resource exhaustion

### Data Privacy
- Files stored locally in configured directories
- No external API calls during processing
- Logs contain minimal sensitive information
- Processed text chunks can be deleted if needed

## Troubleshooting

### Common Issues
1. **"PyPDF2 read error"**: Corrupted or invalid PDF file
2. **"Permission denied"**: Check file system permissions
3. **"No text extracted"**: PDF may be image-based or corrupted
4. **"Chunk creation failed"**: Text may be too short or empty

### Debug Mode
Enable debug logging to see detailed processing information:
```env
DEBUG=true
LOG_LEVEL=DEBUG
```

This will provide detailed logs of each processing step for troubleshooting.
