#!/usr/bin/env python3
"""
Subtitle Embedding Script for Tamir-Hod Project
Automatically embeds .srt subtitle files into corresponding .mp4 video files using FFmpeg.

This script:
- Scans all subfolders for video-subtitle pairs
- Embeds subtitles as hardcoded text (burned-in)
- Preserves original folder structure
- Creates output videos with "_with_subs" suffix
- Maintains video quality and encoding settings

Requirements:
- FFmpeg must be installed and accessible in PATH
- Python 3.6+
"""

import os
import subprocess
import sys
from pathlib import Path
import logging
from typing import List, Tuple, Optional
import re

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('subtitle_embedding.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class SubtitleEmbedder:
    """Handles embedding of subtitles into videos using FFmpeg."""
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.ffmpeg_path = self._find_ffmpeg()
        
    def _find_ffmpeg(self) -> str:
        """Find FFmpeg executable in system PATH."""
        try:
            # Try to run ffmpeg -version
            result = subprocess.run(['ffmpeg', '-version'], 
                                 capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                logger.info("FFmpeg found in system PATH")
                return 'ffmpeg'
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        
        # Check common installation paths on Windows
        common_paths = [
            r'C:\ffmpeg\bin\ffmpeg.exe',
            r'C:\Program Files\ffmpeg\bin\ffmpeg.exe',
            r'C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe'
        ]
        
        # Check local project directory for FFmpeg
        local_ffmpeg = self.project_root / 'tools' / 'ffmpeg-master-latest-win64-gpl' / 'bin' / 'ffmpeg.exe'
        if local_ffmpeg.exists():
            logger.info(f"FFmpeg found in project directory: {local_ffmpeg}")
            return str(local_ffmpeg)
        
        for path in common_paths:
            if os.path.exists(path):
                logger.info(f"FFmpeg found at: {path}")
                return path
        
        raise FileNotFoundError(
            "FFmpeg not found. Please install FFmpeg and ensure it's in your PATH, "
            "or provide the full path to the ffmpeg executable."
        )
    
    def find_video_subtitle_pairs(self) -> List[Tuple[Path, Path]]:
        """Find all video-subtitle pairs in the project directory."""
        pairs = []
        
        for root, dirs, files in os.walk(self.project_root):
            root_path = Path(root)
            
            # Find all video files
            video_files = [f for f in files if f.lower().endswith(('.mp4', '.avi', '.mov', '.mkv'))]
            
            for video_file in video_files:
                video_path = root_path / video_file
                
                # Look for corresponding subtitle file
                subtitle_file = self._find_matching_subtitle(video_file, root_path)
                
                if subtitle_file:
                    pairs.append((video_path, subtitle_file))
                    logger.info(f"Found pair: {video_path.name} <-> {subtitle_file.name}")
                else:
                    logger.warning(f"No subtitle found for: {video_path.name}")
        
        return pairs
    
    def _find_matching_subtitle(self, video_file: str, directory: Path) -> Optional[Path]:
        """Find matching subtitle file for a given video file."""
        video_name = Path(video_file).stem
        
        # Look for subtitle files with similar names
        subtitle_extensions = ['.srt', '.vtt', '.ass', '.ssa']
        
        for ext in subtitle_extensions:
            # Try exact match first
            subtitle_file = directory / f"{video_name}{ext}"
            if subtitle_file.exists():
                return subtitle_file
            
            # Try with language suffix (e.g., -English.srt)
            subtitle_file = directory / f"{video_name}-English{ext}"
            if subtitle_file.exists():
                return subtitle_file
            
            # Try with part suffix (e.g., part1_1_25_30-1_27_10 -English.srt)
            subtitle_file = directory / f"{video_name} -English{ext}"
            if subtitle_file.exists():
                return subtitle_file
        
        return None
    
    def embed_subtitles(self, video_path: Path, subtitle_path: Path, output_path: Path) -> bool:
        """Embed subtitles into video using FFmpeg."""
        try:
            # Create output directory if it doesn't exist
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # FFmpeg command to embed subtitles
            # Change to the video directory to avoid path issues
            video_dir = video_path.parent
            video_name = video_path.name
            subtitle_name = subtitle_path.name
            output_name = output_path.name
            
            # Change to video directory and use relative paths
            original_cwd = os.getcwd()
            os.chdir(video_dir)
            
            try:
                cmd = [
                    self.ffmpeg_path,
                    '-i', video_name,                    # Input video (relative path)
                    '-vf', f'subtitles={subtitle_name}', # Embed subtitles (relative path)
                    '-c:v', 'libx264',                   # Video codec
                    '-c:a', 'copy',                      # Copy audio (no re-encoding)
                    '-preset', 'medium',                  # Encoding preset
                    '-crf', '23',                        # Quality setting (lower = better quality)
                    '-y',                                # Overwrite output file
                    output_name                           # Output file (relative path)
                ]
                
                logger.info(f"Running FFmpeg from directory: {video_dir}")
                logger.info(f"Command: {' '.join(cmd)}")
                
                # Run FFmpeg command
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=3600  # 1 hour timeout
                )
                
                # Change back to original directory
                os.chdir(original_cwd)
                
                if result.returncode == 0:
                    logger.info(f"Successfully embedded subtitles: {output_path.name}")
                    return True
                else:
                    logger.error(f"FFmpeg failed for {video_path.name}")
                    logger.error(f"Error: {result.stderr}")
                    return False
                    
            except Exception as e:
                # Ensure we change back to original directory even if there's an error
                os.chdir(original_cwd)
                logger.error(f"Error processing {video_path.name}: {str(e)}")
                return False
            
            logger.info(f"Embedding subtitles: {video_path.name}")
            logger.info(f"Output: {output_path.name}")
            
            # Run FFmpeg command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=3600  # 1 hour timeout
            )
            
            if result.returncode == 0:
                logger.info(f"Successfully embedded subtitles: {output_path.name}")
                return True
            else:
                logger.error(f"FFmpeg failed for {video_path.name}")
                logger.error(f"Error: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error(f"FFmpeg timed out for {video_path.name}")
            return False
        except Exception as e:
            logger.error(f"Error processing {video_path.name}: {str(e)}")
            return False
    
    def process_all_videos(self) -> None:
        """Process all video-subtitle pairs in the project."""
        logger.info("Starting subtitle embedding process...")
        
        # Find all video-subtitle pairs
        pairs = self.find_video_subtitle_pairs()
        
        if not pairs:
            logger.warning("No video-subtitle pairs found!")
            return
        
        logger.info(f"Found {len(pairs)} video-subtitle pairs")
        
        # Process each pair
        successful = 0
        failed = 0
        
        for video_path, subtitle_path in pairs:
            # Create output path with "_with_subs" suffix
            output_name = f"{video_path.stem}_with_subs{video_path.suffix}"
            output_path = video_path.parent / output_name
            
            # Skip if output already exists
            if output_path.exists():
                logger.info(f"Output already exists, skipping: {output_path.name}")
                continue
            
            # Embed subtitles
            if self.embed_subtitles(video_path, subtitle_path, output_path):
                successful += 1
            else:
                failed += 1
        
        # Summary
        logger.info(f"Processing complete!")
        logger.info(f"Successful: {successful}")
        logger.info(f"Failed: {failed}")
        logger.info(f"Total processed: {len(pairs)}")

def main():
    """Main function to run the subtitle embedding process."""
    try:
        # Get project root directory
        project_root = r"C:\Users\lirdi\Desktop\Tel-Hai\Tamir-Hod"
        
        if not os.path.exists(project_root):
            logger.error(f"Project directory not found: {project_root}")
            sys.exit(1)
        
        # Create embedder instance
        embedder = SubtitleEmbedder(project_root)
        
        # Process all videos
        embedder.process_all_videos()
        
    except FileNotFoundError as e:
        logger.error(f"FFmpeg not found: {e}")
        logger.error("Please install FFmpeg from: https://ffmpeg.org/download.html")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
