"""
Main window UI for the Subtitle Editor application.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import logging

from src.ui.video_panel import VideoPanel
from src.ui.subtitle_panel import SubtitlePanel
from src.ui.timeline_panel import TimelinePanel
from src.ui.preview_panel import PreviewPanel
from src.utils.logger import get_logger

logger = get_logger(__name__)

class MainWindow:
    """Main application window."""
    
    def __init__(self, root, file_manager, video_processor, subtitle_editor, preview_player):
        """Initialize main window."""
        self.root = root
        self.file_manager = file_manager
        self.video_processor = video_processor
        self.subtitle_editor = subtitle_editor
        self.preview_player = preview_player
        
        self.logger = logger
        
        # Initialize UI components
        self.setup_ui()
        self.setup_bindings()
        
        logger.info("Main window initialized")
        
    def setup_ui(self):
        """Setup the main user interface."""
        # Configure grid weights
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        
        # Create main toolbar
        self.create_toolbar()
        
        # Create left panel (video and subtitle info)
        self.create_left_panel()
        
        # Create center panel (timeline and preview)
        self.create_center_panel()
        
        # Create right panel (subtitle editor)
        self.create_right_panel()
        
        # Create status bar
        self.create_status_bar()
        
    def create_toolbar(self):
        """Create the main toolbar."""
        toolbar_frame = ttk.Frame(self.root, relief="groove", borderwidth=1)
        toolbar_frame.grid(row=0, column=0, columnspan=3, sticky="ew", padx=5, pady=5)
        
        # File operations
        file_frame = ttk.LabelFrame(toolbar_frame, text="File Operations", padding=5)
        file_frame.pack(side="left", padx=5, fill="y")
        
        ttk.Button(file_frame, text="Open Video", command=self.open_video).pack(side="left", padx=2)
        ttk.Button(file_frame, text="Open Subtitle", command=self.open_subtitle).pack(side="left", padx=2)
        ttk.Button(file_frame, text="Save Subtitle", command=self.save_subtitle).pack(side="left", padx=2)
        ttk.Button(file_frame, text="Export Video", command=self.export_video).pack(side="left", padx=2)
        
        # Edit operations
        edit_frame = ttk.LabelFrame(toolbar_frame, text="Edit Operations", padding=5)
        edit_frame.pack(side="left", padx=5, fill="y")
        
        ttk.Button(edit_frame, text="Add Subtitle", command=self.add_subtitle).pack(side="left", padx=2)
        ttk.Button(edit_frame, text="Delete Subtitle", command=self.delete_subtitle).pack(side="left", padx=2)
        ttk.Button(edit_frame, text="Timeline Editor", command=self.open_timeline_editor).pack(side="left", padx=2)
        
        # View operations
        view_frame = ttk.LabelFrame(toolbar_frame, text="View Operations", padding=5)
        view_frame.pack(side="left", padx=5, fill="y")
        
        ttk.Button(view_frame, text="Preview Player", command=self.open_preview_player).pack(side="left", padx=2)
        ttk.Button(view_frame, text="Subtitle List", command=self.open_subtitle_list).pack(side="left", padx=2)
        
    def create_left_panel(self):
        """Create the left panel with video and subtitle information."""
        left_frame = ttk.Frame(self.root, relief="groove", borderwidth=1)
        left_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        left_frame.grid_rowconfigure(1, weight=1)
        
        # Video information panel
        self.video_panel = VideoPanel(left_frame, self.video_processor)
        self.video_panel.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        # Subtitle information panel
        self.subtitle_panel = SubtitlePanel(left_frame, self.subtitle_editor)
        self.subtitle_panel.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
    def create_center_panel(self):
        """Create the center panel with timeline and preview."""
        center_frame = ttk.Frame(self.root, relief="groove", borderwidth=1)
        center_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        center_frame.grid_rowconfigure(0, weight=1)
        center_frame.grid_columnconfigure(0, weight=1)
        
        # Timeline panel
        self.timeline_panel = TimelinePanel(center_frame, self.video_processor, self.subtitle_editor)
        self.timeline_panel.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Preview panel
        self.preview_panel = PreviewPanel(center_frame, self.video_processor, self.subtitle_editor)
        self.preview_panel.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
    def create_right_panel(self):
        """Create the right panel with subtitle editor."""
        right_frame = ttk.Frame(self.root, relief="groove", borderwidth=1)
        right_frame.grid(row=1, column=2, sticky="nsew", padx=5, pady=5)
        right_frame.grid_rowconfigure(0, weight=1)
        
        # Subtitle editor panel
        self.subtitle_panel = SubtitlePanel(right_frame, self.subtitle_editor)
        self.subtitle_panel.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
    def create_status_bar(self):
        """Create the status bar."""
        status_frame = ttk.Frame(self.root, relief="sunken", borderwidth=1)
        status_frame.grid(row=2, column=0, columnspan=3, sticky="ew", padx=5, pady=2)
        
        self.status_label = ttk.Label(status_frame, text="Ready")
        self.status_label.pack(side="left", padx=5)
        
        self.progress_bar = ttk.Progressbar(status_frame, mode="determinate")
        self.progress_bar.pack(side="right", padx=5, fill="x", expand=True)
        
    def setup_bindings(self):
        """Setup keyboard and mouse bindings."""
        # Keyboard shortcuts
        self.root.bind("<Control-o>", lambda e: self.open_video())
        self.root.bind("<Control-s>", lambda e: self.save_subtitle())
        self.root.bind("<Control-e>", lambda e: self.export_video())
        self.root.bind("<Control-p>", lambda e: self.open_preview_player())
        self.root.bind("<Control-t>", lambda e: self.open_timeline_editor())
        
        # Window events
        self.root.bind("<Configure>", self.on_window_resize)
        
    def on_window_resize(self, event):
        """Handle window resize events."""
        if event.widget == self.root:
            # Update layout if needed
            pass
            
    def update_status(self, message: str):
        """Update status bar message."""
        self.status_label.config(text=message)
        self.root.update_idletasks()
        
    def update_progress(self, value: int, maximum: int = 100):
        """Update progress bar."""
        self.progress_bar["maximum"] = maximum
        self.progress_bar["value"] = value
        self.root.update_idletasks()
        
    def open_video(self):
        """Open video file."""
        try:
            video_path = self.file_manager.open_video_file()
            if video_path:
                self.video_processor.load_video(video_path)
                self.video_panel.update_video_info(video_path)
                self.timeline_panel.update_timeline()
                self.preview_panel.update_preview(video_path)
                self.update_status(f"Video loaded: {Path(video_path).name}")
                logger.info(f"Video loaded: {video_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open video: {e}")
            logger.error(f"Failed to open video: {e}")
            
    def open_subtitle(self):
        """Open subtitle file."""
        try:
            subtitle_path = self.file_manager.open_subtitle_file()
            if subtitle_path:
                self.subtitle_editor.load_subtitle(subtitle_path)
                self.subtitle_panel.update_subtitle_info(subtitle_path)
                self.timeline_panel.update_timeline()
                self.update_status(f"Subtitle loaded: {Path(subtitle_path).name}")
                logger.info(f"Subtitle loaded: {subtitle_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open subtitle: {e}")
            logger.error(f"Failed to open subtitle: {e}")
            
    def save_subtitle(self):
        """Save subtitle file."""
        try:
            if self.subtitle_editor.has_subtitles():
                path = self.file_manager.save_subtitle_file()
                if path:
                    self.subtitle_editor.save_subtitle(path)
                    self.update_status(f"Subtitle saved: {Path(path).name}")
                    logger.info(f"Subtitle saved: {path}")
            else:
                messagebox.showwarning("Warning", "No subtitles to save")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save subtitle: {e}")
            logger.error(f"Failed to save subtitle: {e}")
            
    def export_video(self):
        """Export video with embedded subtitles."""
        try:
            if not self.video_processor.has_video():
                messagebox.showwarning("Warning", "No video loaded")
                return
                
            if not self.subtitle_editor.has_subtitles():
                messagebox.showwarning("Warning", "No subtitles loaded")
                return
                
            output_path = self.file_manager.save_video_file()
            if output_path:
                self.update_status("Exporting video...")
                self.update_progress(0)
                
                # Export with progress updates
                def progress_callback(progress):
                    self.update_progress(int(progress * 100))
                    
                self.video_processor.export_with_subtitles(
                    self.subtitle_editor.get_subtitles(),
                    output_path,
                    progress_callback
                )
                
                self.update_progress(100)
                self.update_status(f"Video exported: {Path(output_path).name}")
                messagebox.showinfo("Success", f"Video exported to: {output_path}")
                logger.info(f"Video exported: {output_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export video: {e}")
            logger.error(f"Failed to export video: {e}")
            
    def add_subtitle(self):
        """Add new subtitle entry."""
        try:
            self.subtitle_editor.add_subtitle()
            self.subtitle_panel.refresh_subtitle_list()
            self.timeline_panel.load_subtitles(self.subtitle_editor.get_subtitles())
            self.update_status("Subtitle added")
            logger.info("Subtitle added")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add subtitle: {e}")
            logger.error(f"Failed to add subtitle: {e}")
            
    def delete_subtitle(self):
        """Delete selected subtitle entry."""
        try:
            if self.subtitle_editor.delete_selected_subtitle():
                self.subtitle_panel.refresh_subtitle_list()
                self.timeline_panel.load_subtitles(self.subtitle_editor.get_subtitles())
                self.update_status("Subtitle deleted")
                logger.info("Subtitle deleted")
            else:
                messagebox.showwarning("Warning", "No subtitle selected")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete subtitle: {e}")
            logger.error(f"Failed to delete subtitle: {e}")
            
    def open_timeline_editor(self):
        """Open timeline editor window."""
        try:
            self.timeline_panel.show_timeline_editor()
            self.update_status("Timeline editor opened")
            logger.info("Timeline editor opened")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open timeline editor: {e}")
            logger.error(f"Failed to open timeline editor: {e}")
            
    def open_preview_player(self):
        """Open preview player window."""
        try:
            self.preview_panel.show_preview_player()
            self.update_status("Preview player opened")
            logger.info("Preview player opened")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open preview player: {e}")
            logger.error(f"Failed to open preview player: {e}")
            
    def open_subtitle_list(self):
        """Open subtitle list window."""
        try:
            self.subtitle_panel.show_subtitle_list()
            self.update_status("Subtitle list opened")
            logger.info("Subtitle list opened")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open subtitle list: {e}")
            logger.error(f"Failed to open subtitle list: {e}")
            
    def refresh_subtitle_list(self):
        """Refresh subtitle list display."""
        self.subtitle_panel.refresh_subtitle_list()
        self.timeline_panel.load_subtitles(self.subtitle_editor.get_subtitles())
        
    def update_video_info(self, video_path: str):
        """Update video information display."""
        self.video_panel.update_video_info(video_path)
        
    def update_subtitle_info(self, subtitle_path: str):
        """Update subtitle information display."""
        self.subtitle_panel.update_subtitle_info(subtitle_path)
