"""
Core Application Module
Main application class that orchestrates all components.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import logging

from src.core.video_processor import VideoProcessor
from src.core.subtitle_editor import SubtitleEditor
from src.core.preview_player import PreviewPlayer
from src.core.file_manager import FileManager
from src.ui.main_window import MainWindow
from src.utils.logger import get_logger

logger = get_logger(__name__)

class SubtitleEditorApp:
    """Main application class for the Subtitle Editor."""
    
    def __init__(self, config):
        """Initialize the application with configuration."""
        self.config = config
        self.logger = logger
        
        # Initialize core components
        self.file_manager = FileManager(config)
        self.video_processor = VideoProcessor(config)
        self.subtitle_editor = SubtitleEditor(config)
        self.preview_player = PreviewPlayer(config)
        
        # Initialize UI
        self.root = tk.Tk()
        self.main_window = MainWindow(
            self.root,
            self.file_manager,
            self.video_processor,
            self.subtitle_editor,
            self.preview_player
        )
        
        # Setup application lifecycle
        self.setup_application()
        
    def setup_application(self):
        """Setup application window and bindings."""
        self.root.title("Subtitle Editor - Tamir-Hod Project")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 800)
        
        # Center window on screen
        self.center_window()
        
        # Setup close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Setup menu
        self.setup_menu()
        
        logger.info("Application initialized successfully")
        
    def center_window(self):
        """Center the application window on screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        
    def setup_menu(self):
        """Setup application menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Video", command=self.open_video)
        file_menu.add_command(label="Open Subtitle", command=self.open_subtitle)
        file_menu.add_separator()
        file_menu.add_command(label="Save Subtitle", command=self.save_subtitle)
        file_menu.add_command(label="Export Video", command=self.export_video)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Add Subtitle", command=self.add_subtitle)
        edit_menu.add_command(label="Delete Subtitle", command=self.delete_subtitle)
        edit_menu.add_separator()
        edit_menu.add_command(label="Timeline Editor", command=self.open_timeline_editor)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Preview Player", command=self.open_preview_player)
        view_menu.add_command(label="Subtitle List", command=self.open_subtitle_list)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        help_menu.add_command(label="Documentation", command=self.show_documentation)
        
    def open_video(self):
        """Open video file dialog."""
        try:
            video_path = self.file_manager.open_video_file()
            if video_path:
                self.video_processor.load_video(video_path)
                self.main_window.update_video_info(video_path)
                logger.info(f"Video loaded: {video_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open video: {e}")
            logger.error(f"Failed to open video: {e}")
            
    def open_subtitle(self):
        """Open subtitle file dialog."""
        try:
            subtitle_path = self.file_manager.open_subtitle_file()
            if subtitle_path:
                self.subtitle_editor.load_subtitle(subtitle_path)
                self.main_window.update_subtitle_info(subtitle_path)
                logger.info(f"Subtitle loaded: {subtitle_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open subtitle: {e}")
            logger.error(f"Failed to open subtitle: {e}")
            
    def save_subtitle(self):
        """Save subtitle file dialog."""
        try:
            if self.subtitle_editor.has_subtitles():
                path = self.file_manager.save_subtitle_file()
                if path:
                    self.subtitle_editor.save_subtitle(path)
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
                self.video_processor.export_with_subtitles(
                    self.subtitle_editor.get_subtitles(),
                    output_path
                )
                messagebox.showinfo("Success", f"Video exported to: {output_path}")
                logger.info(f"Video exported: {output_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export video: {e}")
            logger.error(f"Failed to export video: {e}")
            
    def add_subtitle(self):
        """Add new subtitle entry."""
        try:
            self.subtitle_editor.add_subtitle()
            self.main_window.refresh_subtitle_list()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add subtitle: {e}")
            logger.error(f"Failed to add subtitle: {e}")
            
    def delete_subtitle(self):
        """Delete selected subtitle entry."""
        try:
            if self.subtitle_editor.delete_selected_subtitle():
                self.main_window.refresh_subtitle_list()
            else:
                messagebox.showwarning("Warning", "No subtitle selected")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete subtitle: {e}")
            logger.error(f"Failed to delete subtitle: {e}")
            
    def open_timeline_editor(self):
        """Open timeline editor window."""
        try:
            self.main_window.open_timeline_editor()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open timeline editor: {e}")
            logger.error(f"Failed to open timeline editor: {e}")
            
    def open_preview_player(self):
        """Open preview player window."""
        try:
            self.main_window.open_preview_player()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open preview player: {e}")
            logger.error(f"Failed to open preview player: {e}")
            
    def open_subtitle_list(self):
        """Open subtitle list window."""
        try:
            self.main_window.open_subtitle_list()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open subtitle list: {e}")
            logger.error(f"Failed to open subtitle list: {e}")
            
    def show_about(self):
        """Show about dialog."""
        about_text = """
Subtitle Editor - Tamir-Hod Project
Version 1.0.0

A professional subtitle editing application with video preview capabilities.

Features:
• Upload video and subtitle files
• Edit subtitle timeline and content
• Preview video with subtitles
• Export embedded videos

Built with Python and Tkinter
        """
        messagebox.showinfo("About", about_text.strip())
        
    def show_documentation(self):
        """Show documentation."""
        messagebox.showinfo("Documentation", "Documentation will be available in the docs/ folder.")
        
    def run(self):
        """Start the application main loop."""
        try:
            logger.info("Starting application main loop")
            self.root.mainloop()
        except Exception as e:
            logger.error(f"Application error: {e}")
            messagebox.showerror("Fatal Error", f"Application error: {e}")
            
    def on_closing(self):
        """Handle application closing."""
        try:
            # Cleanup resources
            self.video_processor.cleanup()
            self.preview_player.cleanup()
            
            logger.info("Application shutting down")
            self.root.destroy()
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
            self.root.destroy()
