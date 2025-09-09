#!/usr/bin/env python3
"""
Subtitle Editor Application - Main Entry Point
Tamir-Hod Project

A professional subtitle editing application with video preview capabilities.
Features:
- Upload video and subtitle files
- Edit subtitle timeline and content
- Preview video with subtitles
- Export embedded videos

Author: AI Assistant
Version: 1.0.0
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / 'src'
sys.path.insert(0, str(src_path))

# Import application components
from core.application import SubtitleEditorApp
from utils.logger import setup_logging
from utils.config import load_config

def main():
    """Main application entry point."""
    try:
        # Setup logging
        setup_logging()
        
        # Load configuration
        config = load_config()
        
        # Create and run the application
        app = SubtitleEditorApp(config)
        app.run()
        
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

