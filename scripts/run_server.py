#!/usr/bin/env python3
"""
AI CareBot Server Launcher

This script ensures the Python path is configured correctly for both
development and production environments, resolving import conflicts
between Uvicorn and Pylance.
"""

import os
import sys
from pathlib import Path

def setup_python_path():
    """Configure Python path to include backend directory."""
    # Get the project root directory
    project_root = Path(__file__).parent.parent
    backend_dir = project_root / "backend"
    
    # Add backend directory to Python path if not already present
    backend_str = str(backend_dir.absolute())
    if backend_str not in sys.path:
        sys.path.insert(0, backend_str)
        print(f"Added to Python path: {backend_str}")
    
    # Set PYTHONPATH environment variable for subprocesses
    current_pythonpath = os.environ.get("PYTHONPATH", "")
    if backend_str not in current_pythonpath:
        if current_pythonpath:
            os.environ["PYTHONPATH"] = f"{backend_str}:{current_pythonpath}"
        else:
            os.environ["PYTHONPATH"] = backend_str
        print(f"Set PYTHONPATH: {os.environ['PYTHONPATH']}")

def main():
    """Main entry point for server launcher."""
    print("AI CareBot Server Launcher")
    print("=" * 40)
    
    # Setup Python path
    setup_python_path()
    
    # Change to backend directory
    backend_dir = Path(__file__).parent.parent / "backend"
    os.chdir(backend_dir)
    print(f"Changed working directory to: {backend_dir.absolute()}")
    
    # Import and run the application
    try:
        import uvicorn
        from app import app
        
        print("Starting FastAPI server with Uvicorn...")
        print("Server will be available at: http://localhost:8000")
        print("API documentation: http://localhost:8000/docs")
        print("Press Ctrl+C to stop the server")
        print("-" * 40)
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            reload=True,
            reload_dirs=[str(backend_dir)],
            log_level="info"
        )
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Make sure all dependencies are installed:")
        print("  pip install -r backend/requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
