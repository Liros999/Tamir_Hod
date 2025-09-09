"""
Subtitle panel UI component for the Subtitle Editor application.
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from src.utils.logger import get_logger

logger = get_logger(__name__)

class SubtitlePanel(ttk.LabelFrame):
    """Subtitle information and editing panel."""
    
    def __init__(self, parent, subtitle_editor):
        """Initialize subtitle panel."""
        super().__init__(parent, text="Subtitle Information", padding=10)
        self.subtitle_editor = subtitle_editor
        self.setup_ui()
        logger.info("Subtitle panel initialized")
        
    def setup_ui(self):
        """Setup the user interface."""
        logger.debug("Setting up subtitle panel UI")
        
        # Subtitle file name
        self.name_label = ttk.Label(self, text="No subtitle loaded")
        self.name_label.pack(anchor="w", pady=2)
        
        # Subtitle count
        self.count_label = ttk.Label(self, text="Subtitles: 0")
        self.count_label.pack(anchor="w", pady=2)
        
        # Subtitle format
        self.format_label = ttk.Label(self, text="Format: --")
        self.format_label.pack(anchor="w", pady=2)
        
        # Subtitle file size
        self.size_label = ttk.Label(self, text="File Size: --")
        self.size_label.pack(anchor="w", pady=2)
        
        # Subtitle list
        list_frame = ttk.Frame(self)
        list_frame.pack(fill="both", expand=True, pady=5)
        
        # Scrollbar for subtitle list
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.subtitle_listbox = tk.Listbox(list_frame, height=8, yscrollcommand=scrollbar.set)
        self.subtitle_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.subtitle_listbox.yview)
        
        # Bind selection event
        self.subtitle_listbox.bind('<<ListboxSelect>>', self.on_subtitle_select)
        
        logger.debug("Subtitle panel UI setup completed")
        
    def update_subtitle_info(self, subtitle_path: str):
        """Update subtitle information display."""
        logger.info(f"=== UPDATING SUBTITLE PANEL ===")
        logger.info(f"Subtitle path: {subtitle_path}")
        
        if subtitle_path:
            path = Path(subtitle_path)
            logger.debug(f"Subtitle path object: {path}")
            
            # Update name
            self.name_label.config(text=f"Name: {path.name}")
            logger.debug(f"Updated name label: {path.name}")
            
            # Update format
            format_ext = path.suffix.lower()
            self.format_label.config(text=f"Format: {format_ext}")
            logger.debug(f"Updated format label: {format_ext}")
            
            # Update file size
            if path.exists():
                size = path.stat().st_size
                size_str = self.format_file_size(size)
                self.size_label.config(text=f"File Size: {size_str}")
                logger.debug(f"Updated file size: {size} bytes -> {size_str}")
            else:
                self.size_label.config(text="File Size: --")
                logger.warning("Subtitle file does not exist")
            
            # Refresh subtitle list
            self.refresh_subtitle_list()
            
        else:
            logger.debug("No subtitle path provided, resetting labels")
            self._reset_labels()
            
        logger.info(f"=== SUBTITLE PANEL UPDATE COMPLETED ===")
        
    def _reset_labels(self):
        """Reset all labels to default values."""
        logger.debug("Resetting subtitle panel labels")
        
        self.name_label.config(text="No subtitle loaded")
        self.count_label.config(text="Subtitles: 0")
        self.format_label.config(text="Format: --")
        self.size_label.config(text="File Size: --")
        self.subtitle_listbox.delete(0, tk.END)
        
        logger.debug("Subtitle panel labels reset completed")
            
    def refresh_subtitle_list(self):
        """Refresh subtitle list display."""
        logger.info(f"=== REFRESHING SUBTITLE LIST ===")
        
        try:
            self.subtitle_listbox.delete(0, tk.END)
            subtitles = self.subtitle_editor.get_subtitles()
            
            logger.debug(f"Got {len(subtitles)} subtitles from editor")
            self.count_label.config(text=f"Subtitles: {len(subtitles)}")
            
            for i, subtitle in enumerate(subtitles):
                try:
                    # Format subtitle entry
                    start_time = self.format_time(subtitle.get('start', 0))
                    end_time = self.format_time(subtitle.get('end', 0))
                    text = subtitle.get('text', '')[:50]  # Truncate long text
                    
                    entry_text = f"{i+1}: {start_time}-{end_time} | {text}"
                    self.subtitle_listbox.insert(tk.END, entry_text)
                    
                    logger.debug(f"Added subtitle {i+1}: {entry_text}")
                    
                except Exception as e:
                    logger.warning(f"Failed to format subtitle {i+1}: {e}")
                    self.subtitle_listbox.insert(tk.END, f"{i+1}: [Error formatting subtitle]")
                    
            logger.info(f"Subtitle list refreshed with {len(subtitles)} entries")
            
        except Exception as e:
            logger.error(f"Failed to refresh subtitle list: {e}", exc_info=True)
            
        logger.info(f"=== SUBTITLE LIST REFRESH COMPLETED ===")
        
    def on_subtitle_select(self, event):
        """Handle subtitle selection event."""
        try:
            selection = self.subtitle_listbox.curselection()
            if selection:
                selected_index = selection[0]
                logger.debug(f"Subtitle selected: index {selected_index}")
                
                # Update subtitle editor selection
                self.subtitle_editor.selected_index = selected_index
                logger.debug(f"Updated subtitle editor selection to index {selected_index}")
            else:
                logger.debug("No subtitle selected")
                self.subtitle_editor.selected_index = -1
                
        except Exception as e:
            logger.error(f"Failed to handle subtitle selection: {e}")
            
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
            
    def show_subtitle_list(self):
        """Show subtitle list window."""
        logger.info("=== SHOWING SUBTITLE LIST WINDOW ===")
        
        try:
            # Create a new window for detailed subtitle list
            subtitle_window = tk.Toplevel()
            subtitle_window.title("Subtitle List")
            subtitle_window.geometry("600x400")
            
            # Create treeview for detailed display
            columns = ('Index', 'Start Time', 'End Time', 'Duration', 'Text')
            tree = ttk.Treeview(subtitle_window, columns=columns, show='headings')
            
            # Configure columns
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=100)
            tree.column('Text', width=200)
            
            # Add scrollbar
            scrollbar = ttk.Scrollbar(subtitle_window, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            # Pack widgets
            tree.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            # Populate with subtitle data
            subtitles = self.subtitle_editor.get_subtitles()
            logger.info(f"Populating subtitle list with {len(subtitles)} entries")
            
            for subtitle in subtitles:
                start_time = self.format_time(subtitle.get('start', 0))
                end_time = self.format_time(subtitle.get('end', 0))
                duration = subtitle.get('end', 0) - subtitle.get('start', 0)
                duration_str = self.format_time(duration)
                text = subtitle.get('text', '')[:50]  # Truncate for display
                
                tree.insert('', 'end', values=(
                    subtitle.get('index', 0),
                    start_time,
                    end_time,
                    duration_str,
                    text
                ))
                
            logger.info("Subtitle list window created successfully")
            
        except Exception as e:
            logger.error(f"Failed to show subtitle list window: {e}", exc_info=True)
            
        logger.info(f"=== SUBTITLE LIST WINDOW COMPLETED ===")
