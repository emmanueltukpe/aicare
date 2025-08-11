# Development Guide

This guide provides detailed information for developers working on the AI CareBot project.

## Development Environment Setup

### Prerequisites
- Python 3.10 or higher
- Git
- Code editor (VS Code recommended)

### Initial Setup
1. Run the setup script: `./scripts/setup.sh`
2. Activate virtual environment: `source carebot-env/bin/activate`
3. Install development dependencies (included in requirements.txt)

## Project Architecture

### Backend Structure
```
backend/
├── app.py          # Main FastAPI application
├── config.py       # Configuration management
├── requirements.txt # Dependencies
└── __init__.py     # Package initialization
```

### Key Components
- **FastAPI App**: Main web application with REST API
- **Configuration**: Environment-based settings management
- **Error Handling**: Global exception handling and logging
- **CORS**: Cross-origin resource sharing for frontend integration

## Development Workflow

### Code Style
- Follow PEP 8 guidelines
- Use type hints for all functions
- Include docstrings for public functions and classes
- Maximum line length: 88 characters (Black default)

### Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend

# Run specific test file
pytest tests/unit/test_app.py -v
```

### Code Formatting
```bash
# Format code
black backend/

# Check formatting
black --check backend/

# Lint code
flake8 backend/
```

### Type Checking
```bash
mypy backend/
```

## API Development

### Adding New Endpoints
1. Define Pydantic models for request/response
2. Implement endpoint function with proper error handling
3. Add comprehensive docstrings
4. Include appropriate HTTP status codes
5. Add unit tests

### Example Endpoint
```python
@app.post("/example", response_model=ExampleResponse, tags=["Example"])
async def example_endpoint(
    request: ExampleRequest,
    settings: Settings = Depends(get_settings)
) -> ExampleResponse:
    """
    Example endpoint description.
    
    Args:
        request: Example request model
        settings: Application settings
        
    Returns:
        ExampleResponse: Example response
        
    Raises:
        HTTPException: If processing fails
    """
    try:
        # Implementation here
        pass
    except Exception as e:
        logger.error(f"Error in example endpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Processing failed"
        )
```

## Configuration Management

### Environment Variables
- Use `.env` file for local development
- Override with environment variables in production
- All settings defined in `config.py`

### Adding New Settings
1. Add field to `Settings` class in `config.py`
2. Include default value and description
3. Update `.env.example` file
4. Document in README.md

## Logging

### Log Levels
- DEBUG: Detailed diagnostic information
- INFO: General information about application flow
- WARNING: Something unexpected happened
- ERROR: Serious problem occurred
- CRITICAL: Very serious error occurred

### Usage
```python
import logging
logger = logging.getLogger(__name__)

logger.info("Processing request")
logger.error(f"Error occurred: {error}")
```

## Database Integration (Future)

When adding database support:
1. Use SQLAlchemy for ORM
2. Implement database models in separate module
3. Use Alembic for migrations
4. Add database configuration to settings

## RAG Implementation (Next Phase)

Components to implement:
1. Document processing pipeline
2. Text chunking and embedding generation
3. Vector database integration
4. Query processing and retrieval
5. Response generation

## Performance Considerations

### Optimization Tips
- Use async/await for I/O operations
- Implement connection pooling for databases
- Cache frequently accessed data
- Use background tasks for heavy processing
- Monitor memory usage with large documents

### Monitoring
- Health check endpoint for load balancers
- Structured logging for observability
- Error tracking and alerting
- Performance metrics collection

## Security Best Practices

### Input Validation
- Use Pydantic models for all inputs
- Validate file types and sizes
- Sanitize user inputs
- Implement rate limiting

### Authentication (Future)
- JWT tokens for API authentication
- Role-based access control
- Secure password handling
- Session management

## Deployment

### Local Development
```bash
# Start development server
cd backend
python app.py

# Or with uvicorn directly
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### Production Considerations
- Use production ASGI server (Gunicorn + Uvicorn)
- Set up reverse proxy (Nginx)
- Configure SSL/TLS certificates
- Implement health checks
- Set up monitoring and logging

## Troubleshooting

### Common Issues
1. **Import errors**: Check Python path and virtual environment
2. **Port conflicts**: Change port in configuration
3. **Dependency issues**: Recreate virtual environment
4. **Permission errors**: Check file permissions

### Debug Mode
Enable debug mode in `.env`:
```
DEBUG=true
LOG_LEVEL=DEBUG
```

## Contributing

### Pull Request Process
1. Create feature branch from main
2. Implement changes with tests
3. Update documentation
4. Ensure all tests pass
5. Submit pull request with description

### Code Review Checklist
- [ ] Code follows style guidelines
- [ ] Tests are included and passing
- [ ] Documentation is updated
- [ ] No security vulnerabilities
- [ ] Performance impact considered
