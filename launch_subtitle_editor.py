#!/usr/bin/env python3
"""
Simple Launcher for Subtitle Editor Application
Tamir-Hod Project

This script provides a simple way to launch the subtitle editor application.
"""

import sys
import os
from pathlib import Path

def main():
    """Launch the subtitle editor application."""
    try:
        # Add src directory to Python path
        src_path = Path(__file__).parent / 'src'
        sys.path.insert(0, str(src_path))
        
        # Import and run the application
        from core.application import SubtitleEditorApp
        from utils.logger import setup_logging
        from utils.config import load_config
        
        # Setup logging
        setup_logging()
        
        # Load configuration
        config = load_config()
        
        # Create and run the application
        app = SubtitleEditorApp(config)
        app.run()
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Please ensure all required modules are available.")
        print("You may need to install dependencies: pip install -r requirements.txt")
        input("Press Enter to exit...")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")
        input("Press Enter to exit...")
        sys.exit(1)

if __name__ == "__main__":
    main()

