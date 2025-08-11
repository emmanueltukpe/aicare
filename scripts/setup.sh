#!/bin/bash

# AI CareBot Setup Script
# This script sets up the development environment for the AI CareBot project

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project configuration
PROJECT_NAME="ai-carebot"
PYTHON_VERSION="3.10"
VENV_NAME="carebot-env"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check Python version
check_python_version() {
    if command_exists python3; then
        PYTHON_CMD="python3"
    elif command_exists python; then
        PYTHON_CMD="python"
    else
        print_error "Python is not installed. Please install Python ${PYTHON_VERSION} or higher."
        exit 1
    fi

    # Check Python version
    PYTHON_VER=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
    REQUIRED_VER="3.10"
    
    if [ "$(printf '%s\n' "$REQUIRED_VER" "$PYTHON_VER" | sort -V | head -n1)" != "$REQUIRED_VER" ]; then
        print_error "Python ${REQUIRED_VER} or higher is required. Found: ${PYTHON_VER}"
        exit 1
    fi
    
    print_success "Python ${PYTHON_VER} found"
}

# Function to create virtual environment
create_virtual_env() {
    print_status "Creating virtual environment: ${VENV_NAME}"
    
    if [ -d "${VENV_NAME}" ]; then
        print_warning "Virtual environment already exists. Removing old environment..."
        rm -rf "${VENV_NAME}"
    fi
    
    $PYTHON_CMD -m venv "${VENV_NAME}"
    
    if [ $? -eq 0 ]; then
        print_success "Virtual environment created successfully"
    else
        print_error "Failed to create virtual environment"
        exit 1
    fi
}

# Function to activate virtual environment
activate_virtual_env() {
    print_status "Activating virtual environment"
    
    # Determine activation script based on OS
    if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
        # Windows (Git Bash/Cygwin)
        ACTIVATE_SCRIPT="${VENV_NAME}/Scripts/activate"
    else
        # Unix-like systems (Linux, macOS)
        ACTIVATE_SCRIPT="${VENV_NAME}/bin/activate"
    fi
    
    if [ -f "${ACTIVATE_SCRIPT}" ]; then
        source "${ACTIVATE_SCRIPT}"
        print_success "Virtual environment activated"
    else
        print_error "Failed to find activation script: ${ACTIVATE_SCRIPT}"
        exit 1
    fi
}

# Function to upgrade pip
upgrade_pip() {
    print_status "Upgrading pip to latest version"
    
    python -m pip install --upgrade pip
    
    if [ $? -eq 0 ]; then
        print_success "Pip upgraded successfully"
    else
        print_error "Failed to upgrade pip"
        exit 1
    fi
}

# Function to install dependencies
install_dependencies() {
    print_status "Installing project dependencies"
    
    if [ -f "backend/requirements.txt" ]; then
        pip install -r backend/requirements.txt
        
        if [ $? -eq 0 ]; then
            print_success "Dependencies installed successfully"
        else
            print_error "Failed to install dependencies"
            exit 1
        fi
    else
        print_error "requirements.txt not found in backend directory"
        exit 1
    fi
}

# Function to create .env file
create_env_file() {
    print_status "Creating environment configuration file"
    
    if [ ! -f "backend/.env" ]; then
        cat > backend/.env << EOF
# AI CareBot Environment Configuration
APP_NAME=AI CareBot
APP_VERSION=0.1.0
DEBUG=true
HOST=0.0.0.0
PORT=8000
RELOAD=true
LOG_LEVEL=INFO

# Model settings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
LLM_MODEL=microsoft/DialoGPT-medium

# File settings
MAX_FILE_SIZE=10485760
MAX_QUERY_LENGTH=500
EOF
        print_success "Environment file created: backend/.env"
    else
        print_warning "Environment file already exists: backend/.env"
    fi
}

# Function to verify installation
verify_installation() {
    print_status "Verifying installation"
    
    # Check if FastAPI is installed
    python -c "import fastapi; print(f'FastAPI version: {fastapi.__version__}')" 2>/dev/null
    if [ $? -eq 0 ]; then
        print_success "FastAPI installation verified"
    else
        print_error "FastAPI installation failed"
        return 1
    fi
    
    # Check if other key packages are installed
    python -c "import streamlit, sentence_transformers, faiss" 2>/dev/null
    if [ $? -eq 0 ]; then
        print_success "Key dependencies verified"
    else
        print_error "Some dependencies may not be installed correctly"
        return 1
    fi
}

# Function to display next steps
show_next_steps() {
    echo ""
    echo "=========================================="
    print_success "AI CareBot setup completed successfully!"
    echo "=========================================="
    echo ""
    echo "Next steps:"
    echo "1. Activate the virtual environment:"
    echo "   source ${VENV_NAME}/bin/activate  # Linux/macOS"
    echo "   ${VENV_NAME}\\Scripts\\activate     # Windows"
    echo ""
    echo "2. Navigate to the backend directory:"
    echo "   cd backend"
    echo ""
    echo "3. Start the FastAPI server:"
    echo "   python app.py"
    echo "   # or"
    echo "   uvicorn app:app --reload"
    echo ""
    echo "4. Access the application:"
    echo "   - API: http://localhost:8000"
    echo "   - Documentation: http://localhost:8000/docs"
    echo "   - Health check: http://localhost:8000/health"
    echo ""
    echo "5. For Streamlit frontend (when implemented):"
    echo "   streamlit run frontend/app.py"
    echo ""
}

# Main setup function
main() {
    echo "=========================================="
    echo "AI CareBot Development Environment Setup"
    echo "=========================================="
    echo ""
    
    # Change to project directory
    cd "$(dirname "$0")/.." || exit 1
    
    print_status "Starting setup in directory: $(pwd)"
    
    # Run setup steps
    check_python_version
    create_virtual_env
    activate_virtual_env
    upgrade_pip
    install_dependencies
    create_env_file
    verify_installation
    
    # Show completion message and next steps
    show_next_steps
}

# Error handling
trap 'print_error "Setup failed. Please check the error messages above."' ERR

# Run main function
main "$@"
