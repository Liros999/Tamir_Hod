"""
Preview panel UI component for the Subtitle Editor application.
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from src.utils.logger import get_logger

logger = get_logger(__name__)

class PreviewPanel(ttk.LabelFrame):
    """Video preview and playback control panel."""
    
    def __init__(self, parent, video_processor, subtitle_editor):
        """Initialize preview panel."""
        super().__init__(parent, text="Video Preview", padding=10)
        self.video_processor = video_processor
        self.subtitle_editor = subtitle_editor
        self.preview_canvas = None
        self.is_playing = False
        self.current_frame = 0
        self.setup_ui()
        logger.info("Preview panel initialized")
        
    def setup_ui(self):
        """Setup the user interface."""
        logger.debug("Setting up preview panel UI")
        
        # Video preview canvas
        self.preview_canvas = tk.Canvas(self, width=640, height=360, 
                                       bg='black', relief='sunken', bd=1)
        self.preview_canvas.pack(fill="both", expand=True, pady=5)
        
        # Add placeholder text
        self.preview_canvas.create_text(320, 180, text="No video loaded", 
                                       fill='white', font=('Arial', 16))
        
        # Playback controls
        controls_frame = ttk.Frame(self)
        controls_frame.pack(fill="x", pady=5)
        
        # Playback buttons
        button_frame = ttk.Frame(controls_frame)
        button_frame.pack(side="left", padx=5)
        
        self.play_btn = ttk.Button(button_frame, text="Play", command=self.play_video)
        self.play_btn.pack(side="left", padx=2)
        
        self.pause_btn = ttk.Button(button_frame, text="Pause", command=self.pause_video)
        self.pause_btn.pack(side="left", padx=2)
        
        self.stop_btn = ttk.Button(button_frame, text="Stop", command=self.stop_video)
        self.stop_btn.pack(side="left", padx=2)
        
        # Time slider
        slider_frame = ttk.Frame(controls_frame)
        slider_frame.pack(side="left", fill="x", expand=True, padx=10)
        
        self.time_slider = ttk.Scale(slider_frame, from_=0, to=100, orient="horizontal", 
                                    command=self.on_slider_change)
        self.time_slider.pack(fill="x", expand=True)
        
        # Time display
        time_frame = ttk.Frame(controls_frame)
        time_frame.pack(side="right", padx=5)
        
        self.current_time_label = ttk.Label(time_frame, text="00:00 / 00:00")
        self.current_time_label.pack()
        
        # Subtitle display
        subtitle_frame = ttk.Frame(self)
        subtitle_frame.pack(fill="x", pady=5)
        
        self.subtitle_label = ttk.Label(subtitle_frame, text="", 
                                       font=('Arial', 12), foreground='white',
                                       background='black', anchor='center')
        self.subtitle_label.pack(fill="x")
        
        logger.debug("Preview panel UI setup completed")
        
    def update_preview(self, video_path: str):
        """Update video preview."""
        logger.info(f"=== UPDATING VIDEO PREVIEW ===")
        logger.info(f"Video path: {video_path}")
        
        try:
            if video_path and self.video_processor.has_video():
                logger.debug("Video processor has video, updating preview")
                
                # Get video info
                info = self.video_processor.get_video_info()
                logger.debug(f"Video info: {info}")
                
                # Update canvas with video frame
                self.load_video_frame()
                
                # Update time slider
                duration = self.video_processor.get_duration()
                if duration > 0:
                    self.time_slider.config(to=duration)
                    logger.debug(f"Updated time slider range: 0-{duration}")
                
                # Update time display
                self.update_time_display()
                
                logger.info("Video preview updated successfully")
                
            else:
                logger.debug("No video loaded, showing placeholder")
                self.show_placeholder()
                
        except Exception as e:
            logger.error(f"Failed to update video preview: {e}", exc_info=True)
            self.show_placeholder()
            
        logger.info(f"=== VIDEO PREVIEW UPDATE COMPLETED ===")
        
    def load_video_frame(self):
        """Load and display video frame."""
        logger.debug("Loading video frame")
        
        try:
            # TODO: Implement actual video frame loading
            # For now, just show a placeholder
            self.preview_canvas.delete("all")
            self.preview_canvas.create_text(320, 180, text="Video Preview\n(Not implemented)", 
                                           fill='white', font=('Arial', 14), justify='center')
            
            logger.debug("Video frame placeholder displayed")
            
        except Exception as e:
            logger.error(f"Failed to load video frame: {e}", exc_info=True)
            self.show_placeholder()
            
    def show_placeholder(self):
        """Show placeholder when no video is loaded."""
        logger.debug("Showing placeholder")
        
        try:
            self.preview_canvas.delete("all")
            self.preview_canvas.create_text(320, 180, text="No video loaded", 
                                           fill='white', font=('Arial', 16))
            
            # Reset controls
            self.time_slider.config(to=100)
            self.current_time_label.config(text="00:00 / 00:00")
            self.subtitle_label.config(text="")
            
            logger.debug("Placeholder displayed")
            
        except Exception as e:
            logger.error(f"Failed to show placeholder: {e}")
            
    def update_time_display(self):
        """Update time display."""
        logger.debug("Updating time display")
        
        try:
            if self.video_processor.has_video():
                duration = self.video_processor.get_duration()
                current_time = self.time_slider.get()
                
                current_str = self.format_time(current_time)
                duration_str = self.format_time(duration)
                
                self.current_time_label.config(text=f"{current_str} / {duration_str}")
                logger.debug(f"Updated time display: {current_str} / {duration_str}")
                
            else:
                self.current_time_label.config(text="00:00 / 00:00")
                logger.debug("No video, reset time display")
                
        except Exception as e:
            logger.error(f"Failed to update time display: {e}")
            self.current_time_label.config(text="00:00 / 00:00")
            
    def update_subtitle_display(self, current_time: float):
        """Update subtitle display for current time."""
        logger.debug(f"Updating subtitle display for time: {current_time}s")
        
        try:
            subtitles = self.subtitle_editor.get_subtitles()
            logger.debug(f"Found {len(subtitles)} subtitles to check")
            
            current_subtitle = None
            for subtitle in subtitles:
                start_time = subtitle.get('start', 0)
                end_time = subtitle.get('end', 0)
                
                if start_time <= current_time <= end_time:
                    current_subtitle = subtitle
                    logger.debug(f"Found current subtitle: {subtitle}")
                    break
                    
            if current_subtitle:
                text = current_subtitle.get('text', '')
                self.subtitle_label.config(text=text)
                logger.debug(f"Displayed subtitle: {text}")
            else:
                self.subtitle_label.config(text="")
                logger.debug("No subtitle for current time")
                
        except Exception as e:
            logger.error(f"Failed to update subtitle display: {e}", exc_info=True)
            self.subtitle_label.config(text="")
            
    def format_time(self, seconds: float) -> str:
        """Format time in seconds to MM:SS format."""
        logger.debug(f"Formatting time: {seconds} seconds")
        
        try:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            
            formatted = f"{minutes:02d}:{secs:02d}"
            logger.debug(f"Formatted time: {seconds}s -> {formatted}")
            return formatted
            
        except Exception as e:
            logger.error(f"Failed to format time {seconds}: {e}")
            return "--:--"
            
    def play_video(self):
        """Start video playback."""
        logger.info("Starting video playback")
        
        try:
            if self.video_processor.has_video():
                self.is_playing = True
                self.play_btn.config(state="disabled")
                self.pause_btn.config(state="normal")
                
                logger.debug("Video playback started")
                # TODO: Implement actual video playback
                
            else:
                logger.warning("No video loaded, cannot play")
                
        except Exception as e:
            logger.error(f"Failed to start video playback: {e}", exc_info=True)
            
    def pause_video(self):
        """Pause video playback."""
        logger.info("Pausing video playback")
        
        try:
            self.is_playing = False
            self.play_btn.config(state="normal")
            self.pause_btn.config(state="disabled")
            
            logger.debug("Video playback paused")
            # TODO: Implement actual video pause
            
        except Exception as e:
            logger.error(f"Failed to pause video playback: {e}", exc_info=True)
            
    def stop_video(self):
        """Stop video playback."""
        logger.info("Stopping video playback")
        
        try:
            self.is_playing = False
            self.play_btn.config(state="normal")
            self.pause_btn.config(state="disabled")
            
            # Reset to beginning
            self.time_slider.set(0)
            self.update_time_display()
            self.update_subtitle_display(0)
            
            logger.debug("Video playback stopped and reset to beginning")
            # TODO: Implement actual video stop
            
        except Exception as e:
            logger.error(f"Failed to stop video playback: {e}", exc_info=True)
            
    def on_slider_change(self, value):
        """Handle time slider change."""
        try:
            current_time = float(value)
            logger.debug(f"Time slider changed to: {current_time}s")
            
            # Update time display
            self.update_time_display()
            
            # Update subtitle display
            self.update_subtitle_display(current_time)
            
            # Update video frame (if not playing)
            if not self.is_playing:
                self.seek_to_time(current_time)
                
        except Exception as e:
            logger.error(f"Failed to handle slider change: {e}")
            
    def seek_to_time(self, time: float):
        """Seek to specific time in video."""
        logger.debug(f"Seeking to time: {time}s")
        
        try:
            # TODO: Implement actual video seeking
            logger.debug(f"Seek functionality not yet implemented for time: {time}s")
            
        except Exception as e:
            logger.error(f"Failed to seek to time {time}: {e}")
            
    def refresh_preview(self):
        """Refresh the video preview."""
        logger.info("Refreshing video preview")
        
        try:
            if self.video_processor.has_video():
                self.load_video_frame()
                self.update_time_display()
                
                current_time = self.time_slider.get()
                self.update_subtitle_display(current_time)
                
                logger.debug("Video preview refreshed")
            else:
                self.show_placeholder()
                logger.debug("No video, showing placeholder")
                
        except Exception as e:
            logger.error(f"Failed to refresh video preview: {e}", exc_info=True)
            self.show_placeholder()
