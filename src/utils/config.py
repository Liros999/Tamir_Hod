"""
Configuration management for the Subtitle Editor application.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ConfigManager:
    """Manages application configuration."""
    
    DEFAULT_CONFIG = {
        "app": {
            "name": "Subtitle Editor",
            "version": "1.0.0",
            "window": {
                "width": 1400,
                "height": 900,
                "min_width": 1200,
                "min_height": 800
            }
        },
        "video": {
            "supported_formats": [".mp4", ".avi", ".mov", ".mkv", ".wmv", ".flv"],
            "max_file_size_mb": 2048,
            "preview_quality": "medium",
            "export_quality": "high"
        },
        "subtitle": {
            "supported_formats": [".srt", ".vtt", ".ass", ".ssa"],
            "default_encoding": "utf-8",
            "auto_save_interval": 300  # 5 minutes
        },
        "ffmpeg": {
            "path": "tools/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe",
            "timeout": 3600,
            "threads": 4
        },
        "ui": {
            "theme": "default",
            "font_family": "Segoe UI",
            "font_size": 10,
            "accent_color": "#0078d4"
        },
        "logging": {
            "level": "INFO",
            "max_file_size_mb": 10,
            "backup_count": 5
        }
    }
    
    def __init__(self, config_file: Optional[Path] = None):
        """Initialize configuration manager."""
        if config_file is None:
            config_file = Path(__file__).parent.parent.parent / 'config' / 'app_config.json'
        
        self.config_file = config_file
        self.config = self.load_config()
        
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    logger.info(f"Configuration loaded from {self.config_file}")
                    return self.merge_configs(self.DEFAULT_CONFIG, config)
            else:
                # Create config directory if it doesn't exist
                self.config_file.parent.mkdir(parents=True, exist_ok=True)
                
                # Save default configuration
                self.save_config(self.DEFAULT_CONFIG)
                logger.info(f"Default configuration created at {self.config_file}")
                return self.DEFAULT_CONFIG
                
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            logger.info("Using default configuration")
            return self.DEFAULT_CONFIG
    
    def save_config(self, config: Dict[str, Any]) -> bool:
        """Save configuration to file."""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            logger.info(f"Configuration saved to {self.config_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False
    
    def merge_configs(self, default: Dict[str, Any], user: Dict[str, Any]) -> Dict[str, Any]:
        """Merge user configuration with defaults."""
        result = default.copy()
        
        def merge_dicts(d1: Dict[str, Any], d2: Dict[str, Any]) -> None:
            for key, value in d2.items():
                if key in d1 and isinstance(d1[key], dict) and isinstance(value, dict):
                    merge_dicts(d1[key], value)
                else:
                    d1[key] = value
        
        merge_dicts(result, user)
        return result
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key (supports dot notation)."""
        try:
            keys = key.split('.')
            value = self.config
            
            for k in keys:
                value = value[k]
            
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> bool:
        """Set configuration value by key (supports dot notation)."""
        try:
            keys = key.split('.')
            config = self.config
            
            # Navigate to the parent of the target key
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            
            # Set the value
            config[keys[-1]] = value
            
            # Save to file
            return self.save_config(self.config)
            
        except Exception as e:
            logger.error(f"Failed to set configuration {key}: {e}")
            return False
    
    def get_video_formats(self) -> list:
        """Get supported video formats."""
        return self.get("video.supported_formats", [])
    
    def get_subtitle_formats(self) -> list:
        """Get supported subtitle formats."""
        return self.get("subtitle.supported_formats", [])
    
    def get_ffmpeg_path(self) -> Path:
        """Get FFmpeg executable path."""
        ffmpeg_path = self.get("ffmpeg.path", "")
        if ffmpeg_path:
            return Path(__file__).parent.parent.parent / ffmpeg_path
        return None
    
    def get_window_size(self) -> tuple:
        """Get default window size."""
        width = self.get("app.window.width", 1400)
        height = self.get("app.window.height", 900)
        return (width, height)
    
    def get_min_window_size(self) -> tuple:
        """Get minimum window size."""
        min_width = self.get("app.window.min_width", 1200)
        min_height = self.get("app.window.min_height", 800)
        return (min_width, min_height)

def load_config() -> ConfigManager:
    """Load application configuration."""
    return ConfigManager()

def get_config() -> ConfigManager:
    """Get global configuration instance."""
    if not hasattr(get_config, '_instance'):
        get_config._instance = load_config()
    return get_config._instance

