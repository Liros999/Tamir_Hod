#!/usr/bin/env python3
"""
Enhanced Subtitle Embedding Script - Quality Preserving Version
Embeds subtitles into videos while maintaining maximum possible quality.
"""

import os
import subprocess
import logging
import re
import time
from pathlib import Path
from typing import List, Tuple, Optional
from datetime import datetime, timedelta

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('subtitle_embedding_quality.log')
    ]
)
logger = logging.getLogger(__name__)

class ProgressTracker:
    """Track FFmpeg encoding progress."""
    
    def __init__(self, total_frames: int = 0):
        self.total_frames = total_frames
        self.current_frame = 0
        self.start_time = time.time()
        self.last_update = time.time()
        
    def update_from_ffmpeg_output(self, line: str):
        """Update progress from FFmpeg output line."""
        # Parse FFmpeg progress output
        # Example: frame= 1234 fps= 45.2 q=18.0 size= 12345kB time=00:00:41.13 bitrate=2456.7kbits/s speed=1.51x
        frame_match = re.search(r'frame=\s*(\d+)', line)
        if frame_match:
            self.current_frame = int(frame_match.group(1))
            
    def get_progress_percentage(self) -> float:
        """Get current progress percentage."""
        if self.total_frames > 0:
            return (self.current_frame / self.total_frames) * 100
        return 0.0
        
    def get_elapsed_time(self) -> float:
        """Get elapsed time in seconds."""
        return time.time() - self.start_time
        
    def get_estimated_remaining_time(self) -> float:
        """Get estimated remaining time in seconds."""
        if self.current_frame > 0:
            elapsed = self.get_elapsed_time()
            frames_per_second = self.current_frame / elapsed
            remaining_frames = self.total_frames - self.current_frame
            return remaining_frames / frames_per_second if frames_per_second > 0 else 0
        return 0
        
    def get_speed(self) -> float:
        """Get current encoding speed (frames per second)."""
        elapsed = self.get_elapsed_time()
        return self.current_frame / elapsed if elapsed > 0 else 0

class QualitySubtitleEmbedder:
    """Enhanced subtitle embedder that preserves maximum video quality."""
    
    def __init__(self, project_root: Path):
        """Initialize the embedder."""
        self.project_root = project_root
        self.ffmpeg_path = self._get_ffmpeg_path()
        
        if not self.ffmpeg_path:
            raise RuntimeError("FFmpeg not found. Please ensure FFmpeg is installed.")
            
        logger.info(f"FFmpeg found at: {self.ffmpeg_path}")
        
    def _get_ffmpeg_path(self) -> Optional[Path]:
        """Get FFmpeg executable path."""
        # Check local project directory for FFmpeg
        local_ffmpeg = self.project_root / 'tools' / 'ffmpeg-master-latest-win64-gpl' / 'bin' / 'ffmpeg.exe'
        if local_ffmpeg.exists():
            logger.info(f"FFmpeg found in project directory: {local_ffmpeg}")
            return local_ffmpeg
            
        # Check system PATH
        try:
            result = subprocess.run(['ffmpeg', '-version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                logger.info("FFmpeg found in system PATH")
                return Path('ffmpeg')
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
            
        logger.error("FFmpeg not found in project directory or system PATH")
        return None
        
    def get_video_info(self, video_path: Path) -> dict:
        """Get detailed video information using FFmpeg."""
        try:
            cmd = [
                str(self.ffmpeg_path),
                '-i', str(video_path),
                '-hide_banner',
                '-select_streams', 'v:0',
                '-show_entries', 'stream=codec_name,width,height,bit_rate,profile,level,r_frame_rate,nb_frames',
                '-of', 'csv=p=0'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and result.stdout.strip():
                # Parse video stream info
                info = result.stdout.strip().split(',')
                if len(info) >= 8:
                    # Parse frame rate
                    fps_parts = info[6].split('/') if info[6] != 'N/A' else ['0', '1']
                    fps = float(fps_parts[0]) / float(fps_parts[1]) if len(fps_parts) == 2 else 0
                    
                    return {
                        'codec': info[0],
                        'width': int(info[1]) if info[1].isdigit() else 0,
                        'height': int(info[2]) if info[2].isdigit() else 0,
                        'bitrate': info[3] if info[3] != 'N/A' else None,
                        'profile': info[4],
                        'level': info[5],
                        'fps': fps,
                        'total_frames': int(info[7]) if info[7].isdigit() else 0
                    }
                    
        except Exception as e:
            logger.error(f"Failed to get video info for {video_path}: {e}")
            
        return {}
        
    def format_time(self, seconds: float) -> str:
        """Format time in HH:MM:SS format."""
        return str(timedelta(seconds=int(seconds)))
        
    def print_progress_bar(self, progress: float, elapsed: float, remaining: float, speed: float, 
                          video_name: str, current_frame: int, total_frames: int):
        """Print a progress bar with detailed information."""
        bar_length = 50
        filled_length = int(bar_length * progress / 100)
        bar = '█' * filled_length + '░' * (bar_length - filled_length)
        
        # Format information
        elapsed_str = self.format_time(elapsed)
        remaining_str = self.format_time(remaining) if remaining > 0 else "??:??:??"
        speed_str = f"{speed:.1f} fps" if speed > 0 else "0 fps"
        progress_str = f"{progress:.1f}%"
        frame_str = f"{current_frame:,}/{total_frames:,}" if total_frames > 0 else f"{current_frame:,}"
        
        # Clear line and print progress
        print(f"\r[{bar}] {progress_str} | {frame_str} frames | {elapsed_str} elapsed | {remaining_str} remaining | {speed_str} | {video_name}", end='', flush=True)
        
    def embed_subtitles_quality_preserving(self, video_path: Path, subtitle_path: Path, 
                                         output_path: Path, method: str = 'high_quality') -> bool:
        """
        Embed subtitles while preserving maximum video quality.
        
        Args:
            video_path: Path to input video file
            subtitle_path: Path to subtitle file
            output_path: Path for output video file
            method: 'high_quality', 'ultra_quality', or 'original_settings'
        """
        try:
            logger.info(f"=== EMBEDDING SUBTITLES WITH QUALITY PRESERVATION ===")
            logger.info(f"Video: {video_path.name}")
            logger.info(f"Subtitle: {subtitle_path.name}")
            logger.info(f"Output: {output_path.name}")
            logger.info(f"Method: {method}")
            
            # Get original video info
            video_info = self.get_video_info(video_path)
            logger.info(f"Original video info: {video_info}")
            
            # Initialize progress tracker
            total_frames = video_info.get('total_frames', 0)
            progress_tracker = ProgressTracker(total_frames)
            
            # Change to video directory for relative paths
            original_dir = os.getcwd()
            video_dir = video_path.parent
            os.chdir(video_dir)
            
            try:
                if method == 'high_quality':
                    # Method 1: High quality re-encoding (visually lossless)
                    cmd = [
                        str(self.ffmpeg_path),
                        '-i', video_path.name,
                        '-vf', f'subtitles={subtitle_path.name}',
                        '-c:v', 'libx264',
                        '-preset', 'veryslow',  # Best quality (slowest encoding)
                        '-crf', '18',  # Visually lossless quality
                        '-c:a', 'copy',  # Copy audio without re-encoding
                        '-progress', 'pipe:1',  # Output progress to stdout
                        '-y',  # Overwrite output
                        output_path.name
                    ]
                    
                    logger.info(f"Using HIGH-QUALITY method - visually lossless quality (CRF 18)")
                    
                elif method == 'ultra_quality':
                    # Method 2: Ultra-high quality settings
                    cmd = [
                        str(self.ffmpeg_path),
                        '-i', video_path.name,
                        '-vf', f'subtitles={subtitle_path.name}',
                        '-c:v', 'libx264',
                        '-preset', 'veryslow',
                        '-crf', '16',  # Ultra-high quality
                        '-x264-params', 'ref=6:bframes=8:me=umh:subme=9:aq-mode=3',
                        '-c:a', 'copy',
                        '-progress', 'pipe:1',
                        '-y',
                        output_path.name
                    ]
                    
                    logger.info(f"Using ULTRA-QUALITY method - maximum quality settings (CRF 16)")
                    
                elif method == 'original_settings':
                    # Method 3: Try to match original video settings
                    cmd = [
                        str(self.ffmpeg_path),
                        '-i', video_path.name,
                        '-vf', f'subtitles={subtitle_path.name}',
                        '-c:v', 'libx264',
                        '-preset', 'medium',  # Balanced quality/speed
                        '-crf', '20',  # Good quality
                        '-c:a', 'copy',
                        '-progress', 'pipe:1',
                        '-y',
                        output_path.name
                    ]
                    
                    logger.info(f"Using ORIGINAL-SETTINGS method - balanced quality/speed")
                    
                else:
                    raise ValueError(f"Unknown method: {method}")
                
                logger.info(f"Running FFmpeg from directory: {video_dir}")
                logger.info(f"Command: {' '.join(cmd)}")
                
                # Start FFmpeg process
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                    universal_newlines=True
                )
                
                # Track progress
                print(f"\nStarting encoding for: {video_path.name}")
                print(f"Total frames: {total_frames:,}" if total_frames > 0 else "Total frames: Unknown")
                print(f"Method: {method}")
                print("-" * 80)
                
                last_progress_update = 0
                
                # Read output line by line
                for line in process.stdout:
                    line = line.strip()
                    
                    # Update progress tracker
                    progress_tracker.update_from_ffmpeg_output(line)
                    
                    # Update progress bar every 0.5 seconds
                    current_time = time.time()
                    if current_time - last_progress_update >= 0.5:
                        progress = progress_tracker.get_progress_percentage()
                        elapsed = progress_tracker.get_elapsed_time()
                        remaining = progress_tracker.get_estimated_remaining_time()
                        speed = progress_tracker.get_speed()
                        
                        self.print_progress_bar(
                            progress, elapsed, remaining, speed,
                            video_path.name,
                            progress_tracker.current_frame,
                            total_frames
                        )
                        
                        last_progress_update = current_time
                
                # Wait for process to complete
                return_code = process.wait()
                
                # Print final progress
                print()  # New line after progress bar
                
                if return_code == 0:
                    logger.info(f"Successfully embedded subtitles: {output_path.name}")
                    
                    # Compare file sizes
                    original_size = video_path.stat().st_size
                    output_size = output_path.stat().st_size
                    
                    logger.info(f"Original size: {original_size:,} bytes ({original_size/1024/1024:.1f} MB)")
                    logger.info(f"Output size: {output_size:,} bytes ({output_size/1024/1024:.1f} MB)")
                    
                    size_diff = abs(output_size - original_size)
                    size_diff_pct = (size_diff / original_size) * 100
                    logger.info(f"Size difference: {size_diff:,} bytes ({size_diff_pct:.2f}%)")
                    
                    if size_diff_pct < 10:
                        logger.info("Excellent! File size well preserved (difference < 10%)")
                    elif size_diff_pct < 25:
                        logger.info("Good! File size reasonably preserved (difference < 25%)")
                    else:
                        logger.warning(f"Significant size difference: {size_diff_pct:.2f}%")
                    
                    return True
                    
                else:
                    logger.error(f"FFmpeg failed with return code: {return_code}")
                    return False
                    
            finally:
                # Restore original directory
                os.chdir(original_dir)
                
        except Exception as e:
            logger.error(f"Failed to embed subtitles: {e}", exc_info=True)
            return False
            
    def find_video_subtitle_pairs(self) -> List[Tuple[Path, Path]]:
        """Find video-subtitle pairs in the project directory."""
        pairs = []
        
        # Search in all subdirectories
        for video_file in self.project_root.rglob("*.mp4"):
            if "with_subs" in video_file.name:
                continue  # Skip already processed files
                
            # Look for corresponding subtitle file (try multiple patterns)
            subtitle_file = None
            
            # Try exact .srt match
            exact_srt = video_file.with_suffix('.srt')
            if exact_srt.exists():
                subtitle_file = exact_srt
            else:
                # Try -English.srt pattern
                english_srt = video_file.parent / f"{video_file.stem}-English.srt"
                if english_srt.exists():
                    subtitle_file = english_srt
                else:
                    # Try other common patterns
                    for pattern in ['-English.srt', '_English.srt', '.en.srt', '.eng.srt']:
                        test_srt = video_file.parent / f"{video_file.stem}{pattern}"
                        if test_srt.exists():
                            subtitle_file = test_srt
                            break
            
            if subtitle_file:
                pairs.append((video_file, subtitle_file))
                logger.info(f"Found pair: {video_file.name} <-> {subtitle_file.name}")
            else:
                logger.warning(f"No subtitle found for: {video_file.name}")
                
        return pairs
        
    def process_all_videos(self, method: str = 'high_quality', force_reprocess: bool = False):
        """Process all video-subtitle pairs."""
        logger.info("=== STARTING QUALITY-PRESERVING SUBTITLE EMBEDDING ===")
        
        pairs = self.find_video_subtitle_pairs()
        logger.info(f"Found {len(pairs)} video-subtitle pairs")
        
        successful = 0
        failed = 0
        total_start_time = time.time()
        
        for i, (video_path, subtitle_path) in enumerate(pairs, 1):
            output_path = video_path.parent / f"{video_path.stem}_with_subs.mp4"
            
            # Check if output already exists
            if output_path.exists() and not force_reprocess:
                logger.info(f"Output already exists, skipping: {output_path.name}")
                continue
                
            # Remove existing output if force reprocess
            if output_path.exists() and force_reprocess:
                output_path.unlink()
                logger.info(f"Removed existing output: {output_path.name}")
            
            print(f"\n{'='*80}")
            print(f"Processing video {i}/{len(pairs)}: {video_path.name}")
            print(f"{'='*80}")
            
            # Process the video
            video_start_time = time.time()
            if self.embed_subtitles_quality_preserving(video_path, subtitle_path, output_path, method):
                successful += 1
                video_time = time.time() - video_start_time
                print(f"✅ Completed in {self.format_time(video_time)}")
            else:
                failed += 1
                print(f"❌ Failed")
                
        total_time = time.time() - total_start_time
        
        print(f"\n{'='*80}")
        print(f"PROCESSING COMPLETE")
        print(f"{'='*80}")
        print(f"Total time: {self.format_time(total_time)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Total processed: {len(pairs)}")
        
        logger.info("=== PROCESSING COMPLETE ===")
        logger.info(f"Total time: {self.format_time(total_time)}")
        logger.info(f"Successful: {successful}")
        logger.info(f"Failed: {failed}")
        logger.info(f"Total processed: {len(pairs)}")

def main():
    """Main function."""
    project_root = Path(__file__).parent
    
    try:
        embedder = QualitySubtitleEmbedder(project_root)
        
        # Process with high quality method
        embedder.process_all_videos(method='high_quality', force_reprocess=True)
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        return 1
        
    return 0

if __name__ == "__main__":
    exit(main())
