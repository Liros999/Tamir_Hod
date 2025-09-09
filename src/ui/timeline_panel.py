"""
Timeline panel UI component for the Subtitle Editor application.
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from src.utils.logger import get_logger

logger = get_logger(__name__)

class TimelinePanel(ttk.LabelFrame):
    """Timeline visualization panel."""
    
    def __init__(self, parent, video_processor, subtitle_editor):
        """Initialize timeline panel."""
        super().__init__(parent, text="Timeline", padding=10)
        self.video_processor = video_processor
        self.subtitle_editor = subtitle_editor
        self.canvas = None
        self.timeline_width = 800
        self.timeline_height = 100
        self.setup_ui()
        logger.info("Timeline panel initialized")
        
    def setup_ui(self):
        """Setup the user interface."""
        logger.debug("Setting up timeline panel UI")
        
        # Timeline canvas
        self.canvas = tk.Canvas(self, width=self.timeline_width, height=self.timeline_height, 
                               bg='white', relief='sunken', bd=1)
        self.canvas.pack(fill="both", expand=True, pady=5)
        
        # Timeline controls
        controls_frame = ttk.Frame(self)
        controls_frame.pack(fill="x", pady=5)
        
        # Zoom controls
        zoom_frame = ttk.LabelFrame(controls_frame, text="Zoom", padding=5)
        zoom_frame.pack(side="left", padx=5)
        
        self.zoom_in_btn = ttk.Button(zoom_frame, text="Zoom In", command=self.zoom_in)
        self.zoom_in_btn.pack(side="left", padx=2)
        
        self.zoom_out_btn = ttk.Button(zoom_frame, text="Zoom Out", command=self.zoom_out)
        self.zoom_out_btn.pack(side="left", padx=2)
        
        # Time display
        time_frame = ttk.LabelFrame(controls_frame, text="Time", padding=5)
        time_frame.pack(side="right", padx=5)
        
        self.current_time_label = ttk.Label(time_frame, text="00:00 / 00:00")
        self.current_time_label.pack()
        
        # Bind mouse events
        self.canvas.bind('<Button-1>', self.on_canvas_click)
        self.canvas.bind('<B1-Motion>', self.on_canvas_drag)
        
        logger.debug("Timeline panel UI setup completed")
        
    def update_timeline(self):
        """Update timeline display."""
        logger.info(f"=== UPDATING TIMELINE ===")
        
        try:
            # Clear canvas
            self.canvas.delete("all")
            logger.debug("Cleared timeline canvas")
            
            # Get video duration
            duration = self.video_processor.get_duration()
            logger.debug(f"Video duration: {duration} seconds")
            
            if duration <= 0:
                logger.warning("Invalid video duration, cannot update timeline")
                self.current_time_label.config(text="00:00 / 00:00")
                return
                
            # Draw timeline base
            self.draw_timeline_base(duration)
            logger.debug("Drew timeline base")
            
            # Draw subtitle markers
            self.draw_subtitle_markers(duration)
            logger.debug("Drew subtitle markers")
            
            # Update time display
            self.update_time_display(duration)
            logger.debug("Updated time display")
            
            logger.info(f"Timeline updated successfully for duration: {duration}s")
            
        except Exception as e:
            logger.error(f"Failed to update timeline: {e}", exc_info=True)
            
        logger.info(f"=== TIMELINE UPDATE COMPLETED ===")
        
    def draw_timeline_base(self, duration: float):
        """Draw the base timeline."""
        logger.debug(f"Drawing timeline base for duration: {duration}s")
        
        try:
            # Draw main timeline line
            y_center = self.timeline_height // 2
            self.canvas.create_line(10, y_center, self.timeline_width - 10, y_center, 
                                   fill='black', width=2)
            
            # Draw time markers
            marker_interval = self.calculate_marker_interval(duration)
            logger.debug(f"Marker interval: {marker_interval} seconds")
            
            for time in range(0, int(duration) + 1, marker_interval):
                x = self.time_to_x(time, duration)
                y_top = y_center - 10
                y_bottom = y_center + 10
                
                # Draw marker line
                self.canvas.create_line(x, y_top, x, y_bottom, fill='gray', width=1)
                
                # Draw time label
                time_str = self.format_time(time)
                self.canvas.create_text(x, y_bottom + 15, text=time_str, 
                                       font=('Arial', 8), anchor='n')
                
                logger.debug(f"Drew marker at {time}s -> x={x}, label='{time_str}'")
                
        except Exception as e:
            logger.error(f"Failed to draw timeline base: {e}", exc_info=True)
            
    def draw_subtitle_markers(self, duration: float):
        """Draw subtitle markers on timeline."""
        logger.debug(f"Drawing subtitle markers for duration: {duration}s")
        
        try:
            subtitles = self.subtitle_editor.get_subtitles()
            logger.debug(f"Found {len(subtitles)} subtitles to draw")
            
            y_center = self.timeline_height // 2
            
            for i, subtitle in enumerate(subtitles):
                try:
                    start_time = subtitle.get('start', 0)
                    end_time = subtitle.get('end', 0)
                    
                    # Convert times to x coordinates
                    start_x = self.time_to_x(start_time, duration)
                    end_x = self.time_to_x(end_time, duration)
                    
                    # Draw subtitle block
                    y_top = y_center - 15
                    y_bottom = y_center + 15
                    
                    # Draw rectangle for subtitle
                    self.canvas.create_rectangle(start_x, y_top, end_x, y_bottom, 
                                                fill='lightblue', outline='blue', width=1)
                    
                    # Draw subtitle number
                    self.canvas.create_text(start_x + 5, y_top + 5, 
                                           text=str(i + 1), font=('Arial', 8), 
                                           anchor='nw', fill='darkblue')
                    
                    logger.debug(f"Drew subtitle {i+1}: {start_time}s-{end_time}s -> x={start_x}-{end_x}")
                    
                except Exception as e:
                    logger.warning(f"Failed to draw subtitle {i+1}: {e}")
                    
        except Exception as e:
            logger.error(f"Failed to draw subtitle markers: {e}", exc_info=True)
            
    def calculate_marker_interval(self, duration: float) -> int:
        """Calculate appropriate interval for time markers."""
        logger.debug(f"Calculating marker interval for duration: {duration}s")
        
        try:
            if duration <= 60:  # 1 minute
                interval = 10
            elif duration <= 300:  # 5 minutes
                interval = 30
            elif duration <= 900:  # 15 minutes
                interval = 60
            elif duration <= 3600:  # 1 hour
                interval = 300
            else:  # More than 1 hour
                interval = 600
                
            logger.debug(f"Calculated marker interval: {interval} seconds")
            return interval
            
        except Exception as e:
            logger.error(f"Failed to calculate marker interval: {e}")
            return 60  # Default fallback
            
    def time_to_x(self, time: float, duration: float) -> int:
        """Convert time to x coordinate on timeline."""
        logger.debug(f"Converting time {time}s to x coordinate (duration: {duration}s)")
        
        try:
            if duration <= 0:
                return 10
                
            # Calculate x position (10px margin on each side)
            usable_width = self.timeline_width - 20
            x = 10 + (time / duration) * usable_width
            
            logger.debug(f"Time {time}s -> x={x}")
            return int(x)
            
        except Exception as e:
            logger.error(f"Failed to convert time to x: {e}")
            return 10
            
    def x_to_time(self, x: int, duration: float) -> float:
        """Convert x coordinate to time on timeline."""
        logger.debug(f"Converting x coordinate {x} to time (duration: {duration}s)")
        
        try:
            if duration <= 0:
                return 0.0
                
            # Calculate time from x position
            usable_width = self.timeline_width - 20
            time = ((x - 10) / usable_width) * duration
            
            # Clamp to valid range
            time = max(0.0, min(time, duration))
            
            logger.debug(f"X {x} -> time {time}s")
            return time
            
        except Exception as e:
            logger.error(f"Failed to convert x to time: {e}")
            return 0.0
            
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
            
    def update_time_display(self, duration: float):
        """Update the time display label."""
        logger.debug(f"Updating time display for duration: {duration}s")
        
        try:
            duration_str = self.format_time(duration)
            self.current_time_label.config(text=f"00:00 / {duration_str}")
            logger.debug(f"Updated time display: 00:00 / {duration_str}")
            
        except Exception as e:
            logger.error(f"Failed to update time display: {e}")
            self.current_time_label.config(text="00:00 / 00:00")
            
    def on_canvas_click(self, event):
        """Handle canvas click event."""
        try:
            x = event.x
            duration = self.video_processor.get_duration()
            time = self.x_to_time(x, duration)
            
            logger.debug(f"Canvas clicked at x={x}, time={time}s")
            
            # TODO: Implement seek functionality
            # self.seek_to_time(time)
            
        except Exception as e:
            logger.error(f"Failed to handle canvas click: {e}")
            
    def on_canvas_drag(self, event):
        """Handle canvas drag event."""
        try:
            x = event.x
            duration = self.video_processor.get_duration()
            time = self.x_to_time(x, duration)
            
            logger.debug(f"Canvas dragged to x={x}, time={time}s")
            
            # TODO: Implement seek functionality
            # self.seek_to_time(time)
            
        except Exception as e:
            logger.error(f"Failed to handle canvas drag: {e}")
            
    def zoom_in(self):
        """Zoom in on timeline."""
        logger.info("Zooming in on timeline")
        
        try:
            # TODO: Implement zoom functionality
            logger.debug("Zoom in functionality not yet implemented")
            
        except Exception as e:
            logger.error(f"Failed to zoom in: {e}")
            
    def zoom_out(self):
        """Zoom out on timeline."""
        logger.info("Zooming out on timeline")
        
        try:
            # TODO: Implement zoom functionality
            logger.debug("Zoom out functionality not yet implemented")
            
        except Exception as e:
            logger.error(f"Failed to zoom out: {e}")
            
    def seek_to_time(self, time: float):
        """Seek to specific time on timeline."""
        logger.info(f"Seeking to time: {time}s")
        
        try:
            # TODO: Implement seek functionality
            logger.debug(f"Seek functionality not yet implemented for time: {time}s")
            
        except Exception as e:
            logger.error(f"Failed to seek to time {time}: {e}")
