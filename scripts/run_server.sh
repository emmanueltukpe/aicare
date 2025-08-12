#!/bin/bash

# AI CareBot Server Runner
# This script configures the environment and starts the FastAPI server

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}AI CareBot Server Runner${NC}"
echo "========================================"

# Get script directory and project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PROJECT_ROOT/backend"

echo -e "${BLUE}Project root:${NC} $PROJECT_ROOT"
echo -e "${BLUE}Backend directory:${NC} $BACKEND_DIR"

# Check if virtual environment exists
VENV_DIR="$PROJECT_ROOT/carebot-env"
if [ -d "$VENV_DIR" ]; then
    echo -e "${GREEN}Activating virtual environment...${NC}"
    source "$VENV_DIR/bin/activate"
else
    echo -e "${YELLOW}Warning: Virtual environment not found at $VENV_DIR${NC}"
    echo "Consider running the setup script first: ./scripts/setup.sh"
fi

# Set Python path to include backend directory
export PYTHONPATH="$BACKEND_DIR:$PYTHONPATH"
echo -e "${GREEN}Set PYTHONPATH:${NC} $PYTHONPATH"

# Change to backend directory
cd "$BACKEND_DIR"
echo -e "${GREEN}Changed to backend directory${NC}"

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Warning: .env file not found${NC}"
    echo "Creating basic .env file..."
    cat > .env << EOF
# AI CareBot Environment Configuration
APP_NAME=AI CareBot
APP_VERSION=0.1.0
DEBUG=true
HOST=0.0.0.0
PORT=8000
RELOAD=true
LOG_LEVEL=INFO
PYTHONPATH=.

# Model settings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
LLM_MODEL=microsoft/DialoGPT-medium

# File settings
MAX_FILE_SIZE=10485760
MAX_QUERY_LENGTH=500
EOF
fi

# Start the server
echo "========================================"
echo -e "${GREEN}Starting FastAPI server...${NC}"
echo -e "${BLUE}Server URL:${NC} http://localhost:8000"
echo -e "${BLUE}API Docs:${NC} http://localhost:8000/docs"
echo -e "${BLUE}Health Check:${NC} http://localhost:8000/health"
echo "========================================"
echo "Press Ctrl+C to stop the server"
echo ""

# Run the server
python app.py
