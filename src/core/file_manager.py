"""
File manager module for the Subtitle Editor application.
"""

from tkinter import filedialog
from pathlib import Path
from src.utils.logger import get_logger

logger = get_logger(__name__)

class FileManager:
    """Handles file operations."""
    
    def __init__(self, config):
        """Initialize file manager."""
        self.config = config
        
        logger.info("File manager initialized")
        
    def open_video_file(self) -> str:
        """Open video file dialog."""
        filetypes = [
            ("Video files", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv"),
            ("All files", "*.*")
        ]
        return filedialog.askopenfilename(
            title="Select Video File",
            filetypes=filetypes
        )
        
    def open_subtitle_file(self) -> str:
        """Open subtitle file dialog."""
        filetypes = [
            ("Subtitle files", "*.srt *.vtt *.ass *.ssa"),
            ("All files", "*.*")
        ]
        return filedialog.askopenfilename(
            title="Select Subtitle File",
            filetypes=filetypes
        )
        
    def save_subtitle_file(self) -> str:
        """Save subtitle file dialog."""
        filetypes = [
            ("SRT files", "*.srt"),
            ("VTT files", "*.vtt"),
            ("ASS files", "*.ass"),
            ("All files", "*.*")
        ]
        return filedialog.asksaveasfilename(
            title="Save Subtitle File",
            filetypes=filetypes,
            defaultextension=".srt"
        )
        
    def save_video_file(self) -> str:
        """Save video file dialog."""
        filetypes = [
            ("MP4 files", "*.mp4"),
            ("AVI files", "*.avi"),
            ("MOV files", "*.mov"),
            ("All files", "*.*")
        ]
        return filedialog.asksaveasfilename(
            title="Save Video File",
            filetypes=filetypes,
            defaultextension=".mp4"
        )
