"""
Video panel UI component for the Subtitle Editor application.
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from src.utils.logger import get_logger

logger = get_logger(__name__)

class VideoPanel(ttk.LabelFrame):
    """Video information display panel."""
    
    def __init__(self, parent, video_processor):
        """Initialize video panel."""
        super().__init__(parent, text="Video Information", padding=10)
        self.video_processor = video_processor
        self.setup_ui()
        logger.info("Video panel initialized")
        
    def setup_ui(self):
        """Setup the user interface."""
        logger.debug("Setting up video panel UI")
        
        # Video name
        self.name_label = ttk.Label(self, text="No video loaded")
        self.name_label.pack(anchor="w", pady=2)
        
        # Video duration
        self.duration_label = ttk.Label(self, text="Duration: --:--:--")
        self.duration_label.pack(anchor="w", pady=2)
        
        # Video resolution
        self.resolution_label = ttk.Label(self, text="Resolution: --x--")
        self.resolution_label.pack(anchor="w", pady=2)
        
        # Video codec
        self.codec_label = ttk.Label(self, text="Codec: --")
        self.codec_label.pack(anchor="w", pady=2)
        
        # Video file size
        self.size_label = ttk.Label(self, text="File Size: --")
        self.size_label.pack(anchor="w", pady=2)
        
        # Video FPS
        self.fps_label = ttk.Label(self, text="FPS: --")
        self.fps_label.pack(anchor="w", pady=2)
        
        logger.debug("Video panel UI setup completed")
        
    def update_video_info(self, video_path: str):
        """Update video information display."""
        logger.info(f"=== UPDATING VIDEO PANEL ===")
        logger.info(f"Video path: {video_path}")
        
        if video_path:
            path = Path(video_path)
            logger.debug(f"Video path object: {path}")
            
            # Update name
            self.name_label.config(text=f"Name: {path.name}")
            logger.debug(f"Updated name label: {path.name}")
            
            if self.video_processor.has_video():
                logger.debug("Video processor has video, getting info...")
                info = self.video_processor.get_video_info()
                logger.debug(f"Video info: {info}")
                
                # Update duration
                duration = info.get('duration', 0)
                duration_str = self.format_duration(duration)
                self.duration_label.config(text=f"Duration: {duration_str}")
                logger.debug(f"Updated duration: {duration}s -> {duration_str}")
                
                # Update resolution
                width = info.get('width', 0)
                height = info.get('height', 0)
                self.resolution_label.config(text=f"Resolution: {width}x{height}")
                logger.debug(f"Updated resolution: {width}x{height}")
                
                # Update codec
                codec = info.get('codec', 'unknown')
                self.codec_label.config(text=f"Codec: {codec}")
                logger.debug(f"Updated codec: {codec}")
                
                # Update file size
                size = info.get('size', 0)
                size_str = self.format_file_size(size)
                self.size_label.config(text=f"File Size: {size_str}")
                logger.debug(f"Updated file size: {size} bytes -> {size_str}")
                
                # Update FPS
                fps = info.get('fps', 0)
                self.fps_label.config(text=f"FPS: {fps}")
                logger.debug(f"Updated FPS: {fps}")
                
            else:
                logger.warning("Video processor reports no video loaded")
                self._reset_labels()
        else:
            logger.debug("No video path provided, resetting labels")
            self._reset_labels()
            
        logger.info(f"=== VIDEO PANEL UPDATE COMPLETED ===")
        
    def _reset_labels(self):
        """Reset all labels to default values."""
        logger.debug("Resetting video panel labels")
        
        self.name_label.config(text="No video loaded")
        self.duration_label.config(text="Duration: --:--:--")
        self.resolution_label.config(text="Resolution: --x--")
        self.codec_label.config(text="Codec: --")
        self.size_label.config(text="File Size: --")
        self.fps_label.config(text="FPS: --")
        
        logger.debug("Video panel labels reset completed")
            
    def format_duration(self, seconds: float) -> str:
        """Format duration in seconds to HH:MM:SS format."""
        logger.debug(f"Formatting duration: {seconds} seconds")
        
        try:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            
            formatted = f"{hours:02d}:{minutes:02d}:{secs:02d}"
            logger.debug(f"Formatted duration: {seconds}s -> {formatted}")
            return formatted
            
        except Exception as e:
            logger.error(f"Failed to format duration {seconds}: {e}")
            return "--:--:--"
            
    def format_file_size(self, size_bytes: int) -> str:
        """Format file size in bytes to human readable format."""
        logger.debug(f"Formatting file size: {size_bytes} bytes")
        
        try:
            if size_bytes == 0:
                return "0 B"
                
            units = ['B', 'KB', 'MB', 'GB', 'TB']
            unit_index = 0
            size = float(size_bytes)
            
            while size >= 1024.0 and unit_index < len(units) - 1:
                size /= 1024.0
                unit_index += 1
                
            formatted = f"{size:.1f} {units[unit_index]}"
            logger.debug(f"Formatted file size: {size_bytes} bytes -> {formatted}")
            return formatted
            
        except Exception as e:
            logger.error(f"Failed to format file size {size_bytes}: {e}")
            return "--"
