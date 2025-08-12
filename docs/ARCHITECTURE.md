# AI CareBot Architecture Documentation

This document describes the refactored layered architecture of the AI CareBot backend application, following software engineering best practices and SOLID principles.

## Architecture Overview

The application follows a **layered architecture** pattern with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Application                      │
│                      (app_new.py)                          │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                     Routes Layer                            │
│              (routes/health_routes.py)                     │
│              (routes/pdf_routes.py)                        │
│              (routes/query_routes.py)                      │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                   Controllers Layer                         │
│            (controllers/health_controller.py)              │
│            (controllers/pdf_controller.py)                 │
│            (controllers/query_controller.py)               │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                   Services Layer                            │
│              (services/pdf_service.py)                     │
│              (services/text_service.py)                    │
│              (services/query_service.py)                   │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                 Repositories Layer                          │
│            (repositories/file_repository.py)               │
│            (repositories/pdf_repository.py)                │
│            (repositories/chunk_repository.py)              │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                   Data Models                               │
│                (models/health.py)                          │
│                (models/pdf.py)                             │
│                (models/query.py)                           │
│                (models/general.py)                         │
└─────────────────────────────────────────────────────────────┘
```

## Layer Responsibilities

### 1. Routes Layer (`routes/`)
**Purpose**: Define FastAPI route endpoints and handle HTTP routing.

**Responsibilities**:
- Define API endpoints with decorators
- Handle dependency injection
- Map HTTP requests to controller methods
- Define request/response models
- Handle route-level validation

**Files**:
- `health_routes.py` - Health check and system info endpoints
- `pdf_routes.py` - PDF upload and processing endpoints  
- `query_routes.py` - Query processing and search endpoints

### 2. Controllers Layer (`controllers/`)
**Purpose**: Handle HTTP request/response logic and coordinate between routes and services.

**Responsibilities**:
- Process HTTP requests and responses
- Validate request data
- Call appropriate service methods
- Handle HTTP-specific error responses
- Transform service responses to HTTP responses

**Files**:
- `health_controller.py` - Health check operations
- `pdf_controller.py` - PDF processing operations
- `query_controller.py` - Query processing operations

### 3. Services Layer (`services/`)
**Purpose**: Implement business logic and coordinate between different components.

**Responsibilities**:
- Implement core business logic
- Coordinate between repositories
- Handle complex operations
- Validate business rules
- Transform data between layers

**Files**:
- `pdf_service.py` - PDF processing business logic
- `text_service.py` - Text processing and chunking logic
- `query_service.py` - Query processing and RAG logic

### 4. Repositories Layer (`repositories/`)
**Purpose**: Handle data access and storage operations.

**Responsibilities**:
- File system operations
- Data persistence
- CRUD operations
- Data retrieval and storage
- Abstract storage implementation details

**Files**:
- `file_repository.py` - Base file operations
- `pdf_repository.py` - PDF file management
- `chunk_repository.py` - Text chunk storage

### 5. Models Layer (`models/`)
**Purpose**: Define data structures and validation schemas.

**Responsibilities**:
- Define Pydantic models for request/response
- Data validation and serialization
- Type definitions
- Schema documentation

**Files**:
- `health.py` - Health check models
- `pdf.py` - PDF processing models
- `query.py` - Query processing models
- `general.py` - General application models

### 6. Exceptions Layer (`exceptions/`)
**Purpose**: Define custom exception classes for error handling.

**Responsibilities**:
- Custom exception definitions
- Error categorization
- Error context preservation
- Consistent error handling

**Files**:
- `base.py` - Base exception classes
- `pdf.py` - PDF-specific exceptions
- `file.py` - File operation exceptions

### 7. Utils Layer (`utils.py`)
**Purpose**: Pure utility functions without dependencies.

**Responsibilities**:
- Pure functions
- Text processing utilities
- File name sanitization
- Helper functions

## Design Principles Applied

### SOLID Principles

#### Single Responsibility Principle (SRP)
- Each class has a single, well-defined responsibility
- Controllers handle HTTP concerns only
- Services handle business logic only
- Repositories handle data access only

#### Open/Closed Principle (OCP)
- Services can be extended without modifying existing code
- New repositories can be added for different storage backends
- New controllers can be added for new endpoints

#### Liskov Substitution Principle (LSP)
- Repository implementations can be substituted
- Service implementations follow consistent interfaces

#### Interface Segregation Principle (ISP)
- Small, focused interfaces
- Controllers depend only on needed service methods
- Services depend only on needed repository methods

#### Dependency Inversion Principle (DIP)
- High-level modules don't depend on low-level modules
- Dependencies are injected through constructors
- Abstractions are used instead of concrete implementations

### Additional Design Patterns

#### Dependency Injection
- Services are injected into controllers
- Repositories are injected into services
- Configuration is injected where needed

#### Repository Pattern
- Abstracts data access logic
- Provides consistent interface for data operations
- Enables easy testing with mocks

#### Service Layer Pattern
- Encapsulates business logic
- Provides transaction boundaries
- Coordinates between repositories

## Data Flow

### PDF Upload Flow
```
1. HTTP Request → PDF Route
2. PDF Route → PDF Controller
3. PDF Controller → PDF Service + Text Service
4. PDF Service → PDF Repository
5. Text Service → Chunk Repository
6. Response flows back through layers
```

### Query Processing Flow
```
1. HTTP Request → Query Route
2. Query Route → Query Controller
3. Query Controller → Query Service
4. Query Service → Chunk Repository
5. Response flows back through layers
```

## Error Handling Strategy

### Exception Hierarchy
- `CareBotException` - Base exception
- `ValidationError` - Input validation errors
- `PDFProcessingError` - PDF-specific errors
- `FileOperationError` - File system errors

### Error Flow
1. Exceptions raised in lower layers
2. Caught and handled in controllers
3. Converted to appropriate HTTP responses
4. Logged with context information

## Testing Strategy

### Unit Testing
- Each layer tested independently
- Mocked dependencies
- Focused on single responsibility

### Integration Testing
- Test layer interactions
- Test complete workflows
- Use test doubles for external dependencies

### Test Structure
```
tests/
├── unit/
│   ├── test_services.py
│   ├── test_controllers.py
│   ├── test_repositories.py
│   └── test_models.py
└── integration/
    ├── test_pdf_workflow.py
    └── test_query_workflow.py
```

## Configuration Management

### Settings
- Centralized in `config.py`
- Environment-based configuration
- Type-safe with Pydantic
- Dependency injection for settings

### Directory Structure
- Configurable paths for data storage
- Automatic directory creation
- Environment-specific settings

## Benefits of This Architecture

### Maintainability
- Clear separation of concerns
- Easy to locate and modify code
- Consistent patterns across layers

### Testability
- Easy to mock dependencies
- Isolated unit testing
- Clear test boundaries

### Scalability
- Easy to add new features
- Pluggable components
- Horizontal scaling support

### Flexibility
- Easy to change implementations
- Support for different storage backends
- Configurable components

## Migration from Legacy Code

### Backward Compatibility
- Legacy endpoints still supported
- Gradual migration path
- Same external API contracts

### Code Reuse
- Utility functions preserved
- Configuration system enhanced
- Error handling improved

## Future Enhancements

### Planned Improvements
- Database integration layer
- Caching layer
- Message queue integration
- Microservices decomposition

### Extension Points
- New repository implementations
- Additional service layers
- Enhanced error handling
- Monitoring and metrics
