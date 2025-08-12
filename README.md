# AI CareBot 🤖

An AI-powered customer care agent built with FastAPI, Streamlit, and RAG (Retrieval-Augmented Generation) capabilities. This system provides intelligent customer support by leveraging document knowledge bases and natural language processing.

## 🚀 Features

- **FastAPI Backend**: High-performance REST API with automatic documentation
- **RAG Implementation**: Retrieval-Augmented Generation for accurate responses
- **PDF Processing**: Upload and process PDF documents for knowledge base
- **Vector Search**: FAISS-powered similarity search for relevant information
- **Streamlit Frontend**: User-friendly web interface
- **CPU-Only**: No GPU dependencies, runs on standard hardware
- **Open Source**: Built with free, open-source technologies

## 📁 Project Structure

```
ai-carebot/
├── backend/                 # FastAPI backend application
│   ├── app.py              # Main FastAPI application
│   ├── config.py           # Configuration management
│   ├── requirements.txt    # Python dependencies
│   └── __init__.py         # Package initialization
├── frontend/               # Streamlit frontend (coming soon)
├── data/                   # Data storage
│   ├── pdfs/              # PDF documents storage
│   └── embeddings/        # Vector embeddings storage
├── tests/                  # Test suites
│   ├── unit/              # Unit tests
│   └── integration/       # Integration tests
├── docs/                   # Documentation
├── scripts/               # Utility scripts
│   └── setup.sh           # Environment setup script
└── README.md              # This file
```

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI applications
- **Pydantic**: Data validation and settings management

### AI/ML Components
- **Sentence Transformers**: Text embeddings generation
- **FAISS**: Vector similarity search (CPU version)
- **Transformers**: Hugging Face transformers library
- **PyTorch**: Machine learning framework (CPU version)

### Document Processing
- **PyPDF2**: PDF text extraction
- **Python-DOCX**: Word document processing

### Frontend
- **Streamlit**: Interactive web applications

## 🚀 Quick Start

### Prerequisites

**Note**: This project includes configuration to resolve import conflicts between Uvicorn and Pylance/VS Code. The setup ensures both the server and IDE work correctly with the same import style.

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git

### Installation

1. **Clone the repository** (if applicable):
   ```bash
   git clone <repository-url>
   cd ai-carebot
   ```

2. **Run the setup script**:
   ```bash
   ./scripts/setup.sh
   ```

   This script will:
   - Create a Python virtual environment
   - Install all required dependencies
   - Create configuration files
   - Verify the installation

3. **Activate the virtual environment**:
   ```bash
   # Linux/macOS
   source carebot-env/bin/activate
   
   # Windows
   carebot-env\Scripts\activate
   ```

4. **Start the backend server** (choose one method):

   **Method 1 - Using the provided script (recommended)**:
   ```bash
   # From project root
   ./scripts/run_server.sh
   ```

   **Method 2 - Using Python launcher**:
   ```bash
   # From project root
   python scripts/run_server.py
   ```

   **Method 3 - Traditional method**:
   ```bash
   cd backend
   python app.py
   ```

5. **Access the application**:
   - API: http://localhost:8000
   - Interactive API docs: http://localhost:8000/docs
   - Health check: http://localhost:8000/health

## 📖 API Documentation

### Endpoints

#### Health Check
- **GET** `/health` - Application health status
- **GET** `/` - Welcome message and available endpoints

#### AI Operations
- **POST** `/query` - Process user queries with RAG
- **POST** `/upload` - Upload PDF documents to knowledge base (legacy)
- **POST** `/upload-pdf` - Upload and process PDF documents with text extraction and chunking

### Example Usage

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Query Processing
```bash
curl -X POST "http://localhost:8000/query" \
     -H "Content-Type: application/json" \
     -d '{"query": "How can I reset my password?"}'
```

#### Document Upload
```bash
curl -X POST "http://localhost:8000/upload" \
     -F "file=@document.pdf"
```

## 🔧 Configuration

Configuration is managed through environment variables and the `backend/.env` file:

```env
# Application settings
APP_NAME=AI CareBot
APP_VERSION=0.1.0
HOST=0.0.0.0
PORT=8000

# Model settings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
LLM_MODEL=microsoft/DialoGPT-medium

# File settings
MAX_FILE_SIZE=10485760  # 10MB
MAX_QUERY_LENGTH=500
```

## 🧪 Testing

Run tests using pytest:

```bash
# Install test dependencies (included in requirements.txt)
pip install pytest pytest-asyncio pytest-cov

# Run all tests
pytest

# Run with coverage
pytest --cov=backend

# Run specific test file
pytest tests/unit/test_app.py
```

## 📝 Development

### Code Style
- Follow PEP 8 guidelines
- Use type hints
- Include docstrings for functions and classes
- Format code with Black: `black backend/`
- Lint with Flake8: `flake8 backend/`

### Adding New Features
1. Create feature branch
2. Implement changes with tests
3. Update documentation
4. Submit pull request

## 🚧 Roadmap

- [ ] Complete RAG implementation
- [ ] Streamlit frontend development
- [ ] Advanced document processing
- [ ] User authentication
- [ ] Conversation history
- [ ] Multi-language support
- [ ] Docker containerization
- [ ] Production deployment guides

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🆘 Support

If you encounter any issues:

1. Check the [documentation](docs/)
2. Review existing [issues](issues/)
3. Create a new issue with detailed information

## 🙏 Acknowledgments

- FastAPI team for the excellent web framework
- Hugging Face for transformer models and libraries
- Streamlit team for the frontend framework
- FAISS team for vector search capabilities
