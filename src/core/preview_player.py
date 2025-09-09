"""
Preview player module for the Subtitle Editor application.
"""

from src.utils.logger import get_logger

logger = get_logger(__name__)

class PreviewPlayer:
    """Handles video preview with subtitles."""
    
    def __init__(self, config):
        """Initialize preview player."""
        self.config = config
        
        logger.info("Preview player initialized")
        
    def cleanup(self):
        """Cleanup resources."""
        logger.info("Preview player cleaned up")
