"""
Video processing module for the Subtitle Editor application.
Handles video loading, analysis, and export operations.
"""

import subprocess
import logging
from pathlib import Path
from typing import Optional, Callable
import time
import os

from src.utils.logger import get_logger

logger = get_logger(__name__)

class VideoProcessor:
    """Handles video processing operations."""
    
    def __init__(self, config):
        """Initialize video processor."""
        self.config = config
        self.video_path = None
        self.video_info = {}
        self.ffmpeg_path = self._get_ffmpeg_path()
        
        logger.info("Video processor initialized")
        
    def _get_ffmpeg_path(self) -> Optional[Path]:
        """Get FFmpeg executable path from configuration."""
        logger.debug("Getting FFmpeg path from configuration...")
        ffmpeg_path = self.config.get_ffmpeg_path()
        logger.debug(f"Config returned FFmpeg path: {ffmpeg_path}")
        
        if ffmpeg_path and ffmpeg_path.exists():
            logger.info(f"FFmpeg found at: {ffmpeg_path}")
            return ffmpeg_path
        else:
            logger.error(f"FFmpeg not found in configuration or path doesn't exist: {ffmpeg_path}")
            return None
            
    def load_video(self, video_path: str) -> bool:
        """Load and analyze video file."""
        logger.info(f"=== STARTING VIDEO LOAD PROCESS ===")
        logger.info(f"Input video path: {video_path}")
        
        try:
            video_path = Path(video_path)
            logger.debug(f"Converted to Path object: {video_path}")
            
            if not video_path.exists():
                logger.error(f"Video file not found: {video_path}")
                return False
                
            logger.info(f"Video file exists, size: {video_path.stat().st_size} bytes")
            
            self.video_path = video_path
            logger.debug("Starting video analysis...")
            self.video_info = self._analyze_video(video_path)
            
            logger.info(f"Video analysis completed. Info: {self.video_info}")
            logger.info(f"=== VIDEO LOAD PROCESS COMPLETED ===")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load video: {e}", exc_info=True)
            return False
            
    def _analyze_video(self, video_path: Path) -> dict:
        """Analyze video file using FFmpeg."""
        logger.info(f"=== STARTING VIDEO ANALYSIS ===")
        logger.info(f"Analyzing video: {video_path}")
        
        try:
            if not self.ffmpeg_path:
                logger.error("FFmpeg not available for analysis")
                raise RuntimeError("FFmpeg not available")
                
            logger.debug(f"Using FFmpeg at: {self.ffmpeg_path}")
            
            # Get video information using FFmpeg
            cmd = [
                str(self.ffmpeg_path),
                '-i', str(video_path),
                '-f', 'null',
                '-'
            ]
            
            logger.debug(f"FFmpeg command: {' '.join(cmd)}")
            
            logger.info("Executing FFmpeg command...")
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            logger.debug(f"FFmpeg return code: {result.returncode}")
            logger.debug(f"FFmpeg stdout length: {len(result.stdout)}")
            logger.debug(f"FFmpeg stderr length: {len(result.stderr)}")
            
            if result.stderr:
                logger.debug(f"FFmpeg stderr (first 500 chars): {result.stderr[:500]}")
            
            # Parse FFmpeg output for video information
            logger.info("Parsing FFmpeg output...")
            info = self._parse_ffmpeg_info(result.stderr, video_path)
            
            logger.info(f"Video analysis completed: {info}")
            logger.info(f"=== VIDEO ANALYSIS COMPLETED ===")
            return info
            
        except Exception as e:
            logger.error(f"Failed to analyze video: {e}", exc_info=True)
            return {}
            
    def _parse_ffmpeg_info(self, ffmpeg_output: str, video_path: Path) -> dict:
        """Parse FFmpeg output to extract video information."""
        logger.info(f"=== STARTING FFMPEG OUTPUT PARSING ===")
        logger.debug(f"FFmpeg output length: {len(ffmpeg_output)}")
        
        info = {
            'path': str(video_path),
            'name': video_path.name,
            'size': video_path.stat().st_size,
            'duration': 0,
            'width': 0,
            'height': 0,
            'fps': 0,
            'bitrate': 0,
            'codec': 'unknown'
        }
        
        logger.debug(f"Initial info structure: {info}")
        
        try:
            lines = ffmpeg_output.split('\n')
            logger.debug(f"Parsing {len(lines)} lines from FFmpeg output")
            
            for i, line in enumerate(lines):
                line = line.strip()
                logger.debug(f"Line {i+1}: {line[:100]}...")
                
                # Parse duration
                if 'Duration:' in line:
                    logger.debug(f"Found duration line: {line}")
                    duration_str = line.split('Duration:')[1].split(',')[0].strip()
                    logger.debug(f"Extracted duration string: {duration_str}")
                    info['duration'] = self._parse_duration(duration_str)
                    logger.debug(f"Parsed duration: {info['duration']} seconds")
                    
                # Parse video stream info
                if 'Stream #0:0' in line and 'Video:' in line:
                    logger.debug(f"Found video stream line: {line}")
                    parts = line.split('Video:')[1].split(',')
                    logger.debug(f"Video parts: {parts}")
                    
                    if len(parts) >= 3:
                        # Extract codec
                        info['codec'] = parts[0].strip()
                        logger.debug(f"Extracted codec: {info['codec']}")
                        
                        # Extract resolution
                        resolution_part = parts[2].strip()
                        logger.debug(f"Resolution part: {resolution_part}")
                        
                        if 'x' in resolution_part:
                            res_parts = resolution_part.split('x')
                            logger.debug(f"Resolution parts: {res_parts}")
                            
                            if len(res_parts) >= 2:
                                try:
                                    info['width'] = int(res_parts[0])
                                    info['height'] = int(res_parts[1].split()[0])
                                    logger.debug(f"Extracted resolution: {info['width']}x{info['height']}")
                                except ValueError as e:
                                    logger.warning(f"Failed to parse resolution: {e}")
                                
                        # Extract FPS
                        fps_part = parts[3].strip() if len(parts) >= 4 else ''
                        logger.debug(f"FPS part: {fps_part}")
                        
                        if 'fps' in fps_part:
                            fps_str = fps_part.split('fps')[0].strip()
                            logger.debug(f"FPS string: {fps_str}")
                            try:
                                info['fps'] = float(fps_str)
                                logger.debug(f"Extracted FPS: {info['fps']}")
                            except ValueError as e:
                                logger.warning(f"Failed to parse FPS: {e}")
                                
        except Exception as e:
            logger.error(f"Failed to parse some video info: {e}", exc_info=True)
            
        logger.info(f"Final parsed info: {info}")
        logger.info(f"=== FFMPEG OUTPUT PARSING COMPLETED ===")
        return info
        
    def _parse_duration(self, duration_str: str) -> float:
        """Parse duration string (HH:MM:SS.mm) to seconds."""
        logger.debug(f"Parsing duration string: {duration_str}")
        
        try:
            parts = duration_str.split(':')
            logger.debug(f"Duration parts: {parts}")
            
            if len(parts) == 3:
                hours = int(parts[0])
                minutes = int(parts[1])
                seconds = float(parts[2])
                
                total_seconds = hours * 3600 + minutes * 60 + seconds
                logger.debug(f"Parsed duration: {hours}h {minutes}m {seconds}s = {total_seconds}s")
                return total_seconds
        except Exception as e:
            logger.error(f"Failed to parse duration '{duration_str}': {e}")
            
        return 0.0
        
    def has_video(self) -> bool:
        """Check if video is loaded."""
        has_video = self.video_path is not None and self.video_info
        logger.debug(f"has_video() called: {has_video}")
        return has_video
        
    def get_video_info(self) -> dict:
        """Get video information."""
        logger.debug(f"get_video_info() called, returning: {self.video_info}")
        return self.video_info.copy()
        
    def get_duration(self) -> float:
        """Get video duration in seconds."""
        duration = self.video_info.get('duration', 0.0)
        logger.debug(f"get_duration() called: {duration}")
        return duration
        
    def get_resolution(self) -> tuple:
        """Get video resolution as (width, height)."""
        width = self.video_info.get('width', 0)
        height = self.video_info.get('height', 0)
        resolution = (width, height)
        logger.debug(f"get_resolution() called: {resolution}")
        return resolution
        
    def export_with_subtitles(self, subtitles: list, output_path: str, 
                             progress_callback: Optional[Callable] = None) -> bool:
        """Export video with embedded subtitles."""
        logger.info(f"=== STARTING VIDEO EXPORT ===")
        logger.info(f"Output path: {output_path}")
        logger.info(f"Subtitles count: {len(subtitles)}")
        
        try:
            if not self.has_video():
                logger.error("No video loaded for export")
                raise RuntimeError("No video loaded")
                
            if not self.ffmpeg_path:
                logger.error("FFmpeg not available for export")
                raise RuntimeError("FFmpeg not available")
                
            # Create temporary subtitle file
            logger.info("Creating temporary subtitle file...")
            temp_srt = self._create_temp_srt(subtitles)
            logger.info(f"Temporary subtitle file created: {temp_srt}")
            
            # Export video with subtitles
            logger.info("Starting FFmpeg export...")
            success = self._export_video_ffmpeg(output_path, temp_srt, progress_callback)
            
            # Cleanup temporary file
            if temp_srt.exists():
                temp_srt.unlink()
                logger.info("Temporary subtitle file cleaned up")
                
            logger.info(f"=== VIDEO EXPORT COMPLETED: {success} ===")
            return success
            
        except Exception as e:
            logger.error(f"Failed to export video: {e}", exc_info=True)
            return False
            
    def _create_temp_srt(self, subtitles: list) -> Path:
        """Create temporary SRT file for export."""
        logger.info(f"=== CREATING TEMPORARY SRT FILE ===")
        logger.info(f"Subtitles to process: {len(subtitles)}")
        
        import tempfile
        
        # Create temporary file
        temp_dir = Path(tempfile.gettempdir())
        temp_srt = temp_dir / f"temp_subtitles_{int(time.time())}.srt"
        logger.info(f"Temporary file path: {temp_srt}")
        
        # Write subtitle content
        with open(temp_srt, 'w', encoding='utf-8') as f:
            for i, subtitle in enumerate(subtitles, 1):
                start_time = self._format_time(subtitle.get('start', 0))
                end_time = self._format_time(subtitle.get('end', 0))
                text = subtitle.get('text', '')
                
                logger.debug(f"Writing subtitle {i}: {start_time} --> {end_time} | {text[:50]}...")
                
                f.write(f"{i}\n")
                f.write(f"{start_time} --> {end_time}\n")
                f.write(f"{text}\n\n")
                
        logger.info(f"Temporary SRT file created successfully")
        return temp_srt
        
    def _format_time(self, seconds: float) -> str:
        """Format seconds to SRT time format (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        formatted = f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"
        logger.debug(f"Formatted time {seconds}s -> {formatted}")
        return formatted
        
    def _export_video_ffmpeg(self, output_path: str, subtitle_path: Path,
                             progress_callback: Optional[Callable]) -> bool:
        """Export video using FFmpeg."""
        logger.info(f"=== STARTING FFMPEG EXPORT ===")
        logger.info(f"Video path: {self.video_path}")
        logger.info(f"Subtitle path: {subtitle_path}")
        logger.info(f"Output path: {output_path}")
        
        try:
            # Change to video directory to avoid path issues
            video_dir = self.video_path.parent
            video_name = self.video_path.name
            subtitle_name = subtitle_path.name
            output_name = Path(output_path).name
            
            logger.debug(f"Video directory: {video_dir}")
            logger.debug(f"Video name: {video_name}")
            logger.debug(f"Subtitle name: {subtitle_name}")
            logger.debug(f"Output name: {output_name}")
            
            original_cwd = Path.cwd()
            logger.debug(f"Original working directory: {original_cwd}")
            
            os.chdir(video_dir)
            logger.debug(f"Changed to video directory: {video_dir}")
            
            try:
                # FFmpeg command
                cmd = [
                    str(self.ffmpeg_path),
                    '-i', video_name,
                    '-vf', f'subtitles={subtitle_name}',
                    '-c:v', 'libx264',
                    '-c:a', 'copy',
                    '-preset', 'medium',
                    '-crf', '23',
                    '-y',
                    output_name
                ]
                
                logger.info(f"FFmpeg export command: {' '.join(cmd)}")
                
                # Run FFmpeg
                logger.info("Executing FFmpeg export...")
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=self.config.get('ffmpeg.timeout', 3600)
                )
                
                logger.debug(f"FFmpeg return code: {result.returncode}")
                logger.debug(f"FFmpeg stdout length: {len(result.stdout)}")
                logger.debug(f"FFmpeg stderr length: {len(result.stderr)}")
                
                if result.returncode == 0:
                    logger.info(f"Video exported successfully: {output_path}")
                    return True
                else:
                    logger.error(f"FFmpeg export failed: {result.stderr}")
                    return False
                    
            finally:
                # Change back to original directory
                os.chdir(original_cwd)
                logger.debug(f"Restored working directory: {original_cwd}")
                
        except Exception as e:
            logger.error(f"Failed to export video with FFmpeg: {e}", exc_info=True)
            return False
            
    def cleanup(self):
        """Cleanup resources."""
        logger.info("=== CLEANING UP VIDEO PROCESSOR ===")
        self.video_path = None
        self.video_info = {}
        logger.info("Video processor cleaned up")
