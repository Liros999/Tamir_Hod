"""
Subtitle editor module for the Subtitle Editor application.
"""

import pysrt
import chardet
from pathlib import Path
from src.utils.logger import get_logger

logger = get_logger(__name__)

class SubtitleEditor:
    """Handles subtitle editing operations."""
    
    def __init__(self, config):
        """Initialize subtitle editor."""
        self.config = config
        self.subtitles = []
        self.selected_index = -1
        self.subtitle_path = None
        
        logger.info("Subtitle editor initialized")
        
    def load_subtitle(self, subtitle_path: str) -> bool:
        """Load subtitle file."""
        logger.info(f"=== STARTING SUBTITLE LOAD PROCESS ===")
        logger.info(f"Input subtitle path: {subtitle_path}")
        
        try:
            subtitle_path = Path(subtitle_path)
            logger.debug(f"Converted to Path object: {subtitle_path}")
            
            if not subtitle_path.exists():
                logger.error(f"Subtitle file not found: {subtitle_path}")
                return False
                
            logger.info(f"Subtitle file exists, size: {subtitle_path.stat().st_size} bytes")
            
            self.subtitle_path = subtitle_path
            self.subtitles = []
            
            # Detect file encoding
            logger.info("Detecting file encoding...")
            encoding = self._detect_encoding(subtitle_path)
            logger.info(f"Detected encoding: {encoding}")
            
            # Parse subtitle file based on extension
            file_extension = subtitle_path.suffix.lower()
            logger.info(f"File extension: {file_extension}")
            
            if file_extension == '.srt':
                logger.info("Loading SRT subtitle file...")
                success = self._load_srt_file(subtitle_path, encoding)
            elif file_extension == '.ass':
                logger.info("Loading ASS subtitle file...")
                success = self._load_ass_file(subtitle_path, encoding)
            elif file_extension == '.vtt':
                logger.info("Loading VTT subtitle file...")
                success = self._load_vtt_file(subtitle_path, encoding)
            else:
                logger.warning(f"Unsupported subtitle format: {file_extension}")
                success = False
                
            if success:
                logger.info(f"Successfully loaded {len(self.subtitles)} subtitles")
                logger.info(f"=== SUBTITLE LOAD PROCESS COMPLETED ===")
            else:
                logger.error("Failed to load subtitle file")
                
            return success
            
        except Exception as e:
            logger.error(f"Failed to load subtitle: {e}", exc_info=True)
            return False
            
    def _detect_encoding(self, file_path: Path) -> str:
        """Detect file encoding."""
        logger.debug(f"Detecting encoding for: {file_path}")
        
        try:
            with open(file_path, 'rb') as f:
                raw_data = f.read(10000)  # Read first 10KB for detection
                
            result = chardet.detect(raw_data)
            encoding = result.get('encoding', 'utf-8')
            confidence = result.get('confidence', 0)
            
            logger.debug(f"Encoding detection result: {result}")
            logger.debug(f"Detected encoding: {encoding} (confidence: {confidence})")
            
            return encoding
            
        except Exception as e:
            logger.warning(f"Failed to detect encoding: {e}, using utf-8")
            return 'utf-8'
            
    def _load_srt_file(self, file_path: Path, encoding: str) -> bool:
        """Load SRT subtitle file."""
        logger.info(f"=== LOADING SRT FILE ===")
        logger.info(f"File: {file_path}")
        logger.info(f"Encoding: {encoding}")
        
        try:
            # Read file content
            with open(file_path, 'r', encoding=encoding) as f:
                content = f.read()
                
            logger.debug(f"File content length: {len(content)} characters")
            logger.debug(f"First 500 characters: {content[:500]}")
            
            # Parse with pysrt
            subs = pysrt.from_string(content)
            logger.info(f"Parsed {len(subs)} subtitle entries")
            
            # Convert to internal format
            for i, sub in enumerate(subs):
                subtitle_data = {
                    'index': i + 1,
                    'start': self._time_to_seconds(sub.start),
                    'end': self._time_to_seconds(sub.end),
                    'text': sub.text
                }
                self.subtitles.append(subtitle_data)
                logger.debug(f"Subtitle {i+1}: {subtitle_data}")
                
            logger.info(f"Successfully loaded {len(self.subtitles)} SRT subtitles")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load SRT file: {e}", exc_info=True)
            return False
            
    def _load_ass_file(self, file_path: Path, encoding: str) -> bool:
        """Load ASS subtitle file."""
        logger.info(f"=== LOADING ASS FILE ===")
        logger.info(f"File: {file_path}")
        logger.info(f"Encoding: {encoding}")
        
        try:
            # Read file content
            with open(file_path, 'r', encoding=encoding) as f:
                lines = f.readlines()
                
            logger.debug(f"File has {len(lines)} lines")
            
            # Parse ASS format
            subtitle_lines = []
            in_events_section = False
            
            for i, line in enumerate(lines):
                line = line.strip()
                logger.debug(f"Line {i+1}: {line[:100]}...")
                
                if line == '[Events]':
                    logger.debug("Found Events section")
                    in_events_section = True
                    continue
                    
                if in_events_section and line.startswith('Format:'):
                    logger.debug(f"Format line: {line}")
                    continue
                    
                if in_events_section and line.startswith('Dialogue:'):
                    logger.debug(f"Dialogue line: {line}")
                    subtitle_lines.append(line)
                    
            logger.info(f"Found {len(subtitle_lines)} dialogue lines")
            
            # Parse dialogue lines
            for i, line in enumerate(subtitle_lines):
                try:
                    # ASS format: Dialogue: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
                    parts = line.split(',', 9)  # Split into max 10 parts
                    
                    if len(parts) >= 10:
                        start_time = self._parse_ass_time(parts[1])
                        end_time = self._parse_ass_time(parts[2])
                        text = parts[9]
                        
                        subtitle_data = {
                            'index': i + 1,
                            'start': start_time,
                            'end': end_time,
                            'text': text
                        }
                        self.subtitles.append(subtitle_data)
                        logger.debug(f"ASS Subtitle {i+1}: {subtitle_data}")
                    else:
                        logger.warning(f"Invalid dialogue line format: {line}")
                        
                except Exception as e:
                    logger.warning(f"Failed to parse dialogue line {i+1}: {e}")
                    
            logger.info(f"Successfully loaded {len(self.subtitles)} ASS subtitles")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load ASS file: {e}", exc_info=True)
            return False
            
    def _load_vtt_file(self, file_path: Path, encoding: str) -> bool:
        """Load VTT subtitle file."""
        logger.info(f"=== LOADING VTT FILE ===")
        logger.info(f"File: {file_path}")
        logger.info(f"Encoding: {encoding}")
        
        try:
            # Read file content
            with open(file_path, 'r', encoding=encoding) as f:
                content = f.read()
                
            logger.debug(f"File content length: {len(content)} characters")
            
            # Parse VTT format
            lines = content.split('\n')
            subtitle_blocks = []
            current_block = []
            
            for line in lines:
                line = line.strip()
                
                if line == '':
                    if current_block:
                        subtitle_blocks.append(current_block)
                        current_block = []
                else:
                    current_block.append(line)
                    
            if current_block:
                subtitle_blocks.append(current_block)
                
            logger.info(f"Found {len(subtitle_blocks)} subtitle blocks")
            
            # Parse subtitle blocks
            for i, block in enumerate(subtitle_blocks):
                if len(block) >= 3:
                    try:
                        # Parse timestamp line (format: 00:00:00.000 --> 00:00:00.000)
                        timestamp_line = block[1]
                        start_time, end_time = self._parse_vtt_timestamps(timestamp_line)
                        
                        # Get text (all lines after timestamp)
                        text = '\n'.join(block[2:])
                        
                        subtitle_data = {
                            'index': i + 1,
                            'start': start_time,
                            'end': end_time,
                            'text': text
                        }
                        self.subtitles.append(subtitle_data)
                        logger.debug(f"VTT Subtitle {i+1}: {subtitle_data}")
                        
                    except Exception as e:
                        logger.warning(f"Failed to parse VTT block {i+1}: {e}")
                        
            logger.info(f"Successfully loaded {len(self.subtitles)} VTT subtitles")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load VTT file: {e}", exc_info=True)
            return False
            
    def _time_to_seconds(self, time_obj) -> float:
        """Convert pysrt time object to seconds."""
        try:
            total_seconds = time_obj.hours * 3600 + time_obj.minutes * 60 + time_obj.seconds + time_obj.milliseconds / 1000.0
            logger.debug(f"Converted time {time_obj} to {total_seconds} seconds")
            return total_seconds
        except Exception as e:
            logger.error(f"Failed to convert time {time_obj}: {e}")
            return 0.0
            
    def _parse_ass_time(self, time_str: str) -> float:
        """Parse ASS time format (H:MM:SS.cc) to seconds."""
        logger.debug(f"Parsing ASS time: {time_str}")
        
        try:
            # ASS format: H:MM:SS.cc (centiseconds)
            parts = time_str.split(':')
            if len(parts) == 3:
                hours = int(parts[0])
                minutes = int(parts[1])
                seconds_part = parts[2]
                
                if '.' in seconds_part:
                    seconds, centiseconds = seconds_part.split('.')
                    seconds = int(seconds)
                    centiseconds = int(centiseconds)
                else:
                    seconds = int(seconds_part)
                    centiseconds = 0
                    
                total_seconds = hours * 3600 + minutes * 60 + seconds + centiseconds / 100.0
                logger.debug(f"Parsed ASS time {time_str} -> {total_seconds} seconds")
                return total_seconds
                
        except Exception as e:
            logger.error(f"Failed to parse ASS time '{time_str}': {e}")
            
        return 0.0
        
    def _parse_vtt_timestamps(self, timestamp_line: str) -> tuple:
        """Parse VTT timestamp line to start and end times."""
        logger.debug(f"Parsing VTT timestamps: {timestamp_line}")
        
        try:
            # VTT format: 00:00:00.000 --> 00:00:00.000
            if ' --> ' in timestamp_line:
                start_str, end_str = timestamp_line.split(' --> ')
                start_time = self._parse_vtt_time(start_str)
                end_time = self._parse_vtt_time(end_str)
                logger.debug(f"Parsed VTT timestamps: {start_time}s -> {end_time}s")
                return start_time, end_time
                
        except Exception as e:
            logger.error(f"Failed to parse VTT timestamps '{timestamp_line}': {e}")
            
        return 0.0, 0.0
        
    def _parse_vtt_time(self, time_str: str) -> float:
        """Parse VTT time format (HH:MM:SS.mmm) to seconds."""
        logger.debug(f"Parsing VTT time: {time_str}")
        
        try:
            # VTT format: HH:MM:SS.mmm
            parts = time_str.split(':')
            if len(parts) == 3:
                hours = int(parts[0])
                minutes = int(parts[1])
                seconds_part = parts[2]
                
                if '.' in seconds_part:
                    seconds, milliseconds = seconds_part.split('.')
                    seconds = int(seconds)
                    milliseconds = int(milliseconds)
                else:
                    seconds = int(seconds_part)
                    milliseconds = 0
                    
                total_seconds = hours * 3600 + minutes * 60 + seconds + milliseconds / 1000.0
                logger.debug(f"Parsed VTT time {time_str} -> {total_seconds} seconds")
                return total_seconds
                
        except Exception as e:
            logger.error(f"Failed to parse VTT time '{time_str}': {e}")
            
        return 0.0
        
    def save_subtitle(self, path: str) -> bool:
        """Save subtitle file."""
        logger.info(f"=== STARTING SUBTITLE SAVE ===")
        logger.info(f"Save path: {path}")
        logger.info(f"Subtitles to save: {len(self.subtitles)}")
        
        try:
            if not self.subtitles:
                logger.warning("No subtitles to save")
                return False
                
            # Determine format from file extension
            file_extension = Path(path).suffix.lower()
            logger.info(f"File extension: {file_extension}")
            
            if file_extension == '.srt':
                success = self._save_srt_file(path)
            elif file_extension == '.ass':
                success = self._save_ass_file(path)
            elif file_extension == '.vtt':
                success = self._save_vtt_file(path)
            else:
                logger.error(f"Unsupported save format: {file_extension}")
                return False
                
            if success:
                logger.info(f"Successfully saved {len(self.subtitles)} subtitles to {path}")
                logger.info(f"=== SUBTITLE SAVE COMPLETED ===")
            else:
                logger.error("Failed to save subtitle file")
                
            return success
            
        except Exception as e:
            logger.error(f"Failed to save subtitle: {e}", exc_info=True)
            return False
            
    def _save_srt_file(self, path: str) -> bool:
        """Save subtitles in SRT format."""
        logger.info(f"Saving SRT file: {path}")
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                for i, subtitle in enumerate(self.subtitles, 1):
                    start_time = self._seconds_to_srt_time(subtitle['start'])
                    end_time = self._seconds_to_srt_time(subtitle['end'])
                    text = subtitle['text']
                    
                    f.write(f"{i}\n")
                    f.write(f"{start_time} --> {end_time}\n")
                    f.write(f"{text}\n\n")
                    
            logger.info("SRT file saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save SRT file: {e}")
            return False
            
    def _seconds_to_srt_time(self, seconds: float) -> str:
        """Convert seconds to SRT time format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"
        
    def _save_ass_file(self, path: str) -> bool:
        """Save subtitles in ASS format."""
        logger.info(f"Saving ASS file: {path}")
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                # Write ASS header
                f.write("[Script Info]\n")
                f.write("Title: Subtitle Editor Export\n")
                f.write("ScriptType: v4.00+\n\n")
                
                f.write("[V4+ Styles]\n")
                f.write("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n")
                f.write("Style: Default,Arial,20,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,2,2,10,10,10,1\n\n")
                
                f.write("[Events]\n")
                f.write("Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
                
                # Write subtitle events
                for subtitle in self.subtitles:
                    start_time = self._seconds_to_ass_time(subtitle['start'])
                    end_time = self._seconds_to_ass_time(subtitle['end'])
                    text = subtitle['text']
                    
                    f.write(f"Dialogue: 0,{start_time},{end_time},Default,,0,0,0,,{text}\n")
                    
            logger.info("ASS file saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save ASS file: {e}")
            return False
            
    def _seconds_to_ass_time(self, seconds: float) -> str:
        """Convert seconds to ASS time format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        centisecs = int((seconds % 1) * 100)
        
        return f"{hours}:{minutes:02d}:{secs:02d}.{centisecs:02d}"
        
    def _save_vtt_file(self, path: str) -> bool:
        """Save subtitles in VTT format."""
        logger.info(f"Saving VTT file: {path}")
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write("WEBVTT\n\n")
                
                for i, subtitle in enumerate(self.subtitles, 1):
                    start_time = self._seconds_to_vtt_time(subtitle['start'])
                    end_time = self._seconds_to_vtt_time(subtitle['end'])
                    text = subtitle['text']
                    
                    f.write(f"{i}\n")
                    f.write(f"{start_time} --> {end_time}\n")
                    f.write(f"{text}\n\n")
                    
            logger.info("VTT file saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save VTT file: {e}")
            return False
            
    def _seconds_to_vtt_time(self, seconds: float) -> str:
        """Convert seconds to VTT time format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millisecs:03d}"
        
    def add_subtitle(self):
        """Add new subtitle entry."""
        logger.info("=== ADDING NEW SUBTITLE ===")
        
        try:
            new_subtitle = {
                'index': len(self.subtitles) + 1,
                'start': 0.0,
                'end': 5.0,
                'text': 'New subtitle'
            }
            
            self.subtitles.append(new_subtitle)
            logger.info(f"Added subtitle {new_subtitle['index']}: {new_subtitle}")
            logger.info(f"Total subtitles: {len(self.subtitles)}")
            
        except Exception as e:
            logger.error(f"Failed to add subtitle: {e}", exc_info=True)
        
    def delete_selected_subtitle(self) -> bool:
        """Delete selected subtitle entry."""
        logger.info(f"=== DELETING SELECTED SUBTITLE ===")
        logger.info(f"Selected index: {self.selected_index}")
        
        try:
            if 0 <= self.selected_index < len(self.subtitles):
                deleted_subtitle = self.subtitles.pop(self.selected_index)
                logger.info(f"Deleted subtitle: {deleted_subtitle}")
                
                # Update indices
                for i, subtitle in enumerate(self.subtitles):
                    subtitle['index'] = i + 1
                    
                self.selected_index = -1
                logger.info(f"Remaining subtitles: {len(self.subtitles)}")
                return True
            else:
                logger.warning(f"Invalid selected index: {self.selected_index}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to delete subtitle: {e}", exc_info=True)
            return False
        
    def has_subtitles(self) -> bool:
        """Check if subtitles are loaded."""
        has_subs = len(self.subtitles) > 0
        logger.debug(f"has_subtitles() called: {has_subs} (count: {len(self.subtitles)})")
        return has_subs
        
    def get_subtitles(self) -> list:
        """Get all subtitles."""
        logger.debug(f"get_subtitles() called, returning {len(self.subtitles)} subtitles")
        return self.subtitles.copy()
        
    def cleanup(self):
        """Cleanup resources."""
        logger.info("=== CLEANING UP SUBTITLE EDITOR ===")
        self.subtitles = []
        self.selected_index = -1
        self.subtitle_path = None
        logger.info("Subtitle editor cleaned up")
