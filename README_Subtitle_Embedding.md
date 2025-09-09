# Subtitle Embedding System for Tamir-Hod Project

This system automatically embeds subtitle files (.srt) into corresponding video files (.mp4) using FFmpeg, creating hardcoded subtitles that are permanently visible in the video.

## Features

- **Automatic Detection**: Finds video-subtitle pairs in all subfolders
- **Smart Matching**: Intelligently matches video files with their corresponding subtitle files
- **Quality Preservation**: Maintains video quality while embedding subtitles
- **Batch Processing**: Processes all videos in one run
- **Comprehensive Logging**: Detailed logs for troubleshooting and monitoring
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Requirements

### Software Dependencies
- **Python 3.6+** - [Download here](https://python.org)
- **FFmpeg** - [Download here](https://ffmpeg.org/download.html)

### System Requirements
- Minimum 4GB RAM (8GB+ recommended for large videos)
- Sufficient disk space for output videos (approximately 1.5x input size)
- Windows 10/11, macOS 10.14+, or Linux

## Installation

### 1. Install Python
1. Download Python from [python.org](https://python.org)
2. During installation, ensure "Add Python to PATH" is checked
3. Verify installation: `python --version`

### 2. Install FFmpeg

#### Windows
1. Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extract to `C:\ffmpeg\`
3. Add `C:\ffmpeg\bin\` to your system PATH
4. Verify installation: `ffmpeg -version`

#### Alternative Windows Installation (Chocolatey)
```powershell
choco install ffmpeg
```

#### macOS
```bash
brew install ffmpeg
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install ffmpeg
```

## Usage

### Quick Start

1. **Navigate to the project directory:**
   ```powershell
   cd "C:\Users\lirdi\Desktop\Tel-Hai\Tamir-Hod"
   ```

2. **Run the subtitle embedding:**
   ```powershell
   .\run_subtitle_embedding.ps1
   ```

### Command Line Options

#### PowerShell Script
```powershell
# Basic usage
.\run_subtitle_embedding.ps1

# Force overwrite existing files
.\run_subtitle_embedding.ps1 -Force

# Show help
.\run_subtitle_embedding.ps1 -Help
```

#### Batch File
```cmd
# Basic usage
run_subtitle_embedding.bat
```

#### Python Script Directly
```bash
python embed_subtitles.py
```

## How It Works

### 1. File Discovery
The script scans all subfolders in the project directory and looks for:
- Video files: `.mp4`, `.avi`, `.mov`, `.mkv`
- Subtitle files: `.srt`, `.vtt`, `.ass`, `.ssa`

### 2. Smart Matching
The script intelligently matches video files with subtitle files using:
- Exact name matches
- Language suffix patterns (e.g., `-English.srt`)
- Part number patterns (e.g., `part1_1_25_30-1_27_10 -English.srt`)

### 3. Subtitle Embedding
For each matched pair, FFmpeg:
- Embeds subtitles as hardcoded text
- Preserves original video quality
- Copies audio without re-encoding
- Creates output with `_with_subs` suffix

### 4. Output Structure
```
Original: video.mp4 + video.srt
Output:  video_with_subs.mp4
```

## File Structure

```
Tamir-Hod/
├── Telma-Peer/
│   ├── Telma_Peer_28_59_23-31_32_04.mp4
│   ├── Telma_Peer_28_59_23-31_32_04-English.srt
│   └── Telma_Peer_28_59_23-31_32_04_with_subs.mp4 (output)
├── Miriam-Harel/
│   ├── Miriam_Harel_part1_1_25_30-1_27_10 .mp4
│   ├── Miriam_Harel_part1_1_25_30-1_27_10 -English.srt
│   ├── Miriam_Harel_part1_1_25_30-1_27_10 _with_subs.mp4 (output)
│   ├── Miriam_Harel_part2_1_33_30-1_44_40.mp4
│   ├── Miriam_Harel_part2_1_33_30-1_44_40-English.srt
│   └── Miriam_Harel_part2_1_33_30-1_44_40_with_subs.mp4 (output)
├── embed_subtitles.py
├── run_subtitle_embedding.ps1
├── run_subtitle_embedding.bat
├── subtitle_embedding.log
└── README_Subtitle_Embedding.md
```

## Configuration

### FFmpeg Settings
The script uses these FFmpeg parameters for optimal quality:
- **Video Codec**: `libx264` (H.264)
- **Audio**: Copy (no re-encoding)
- **Quality**: CRF 23 (high quality)
- **Preset**: Medium (good balance of speed/quality)

### Customization
To modify FFmpeg settings, edit the `embed_subtitles.py` file:
```python
cmd = [
    self.ffmpeg_path,
    '-i', str(video_path),
    '-vf', f'subtitles={subtitle_path}',
    '-c:v', 'libx264',        # Change video codec
    '-c:a', 'copy',           # Change audio handling
    '-preset', 'medium',       # Change encoding preset
    '-crf', '23',             # Change quality (18-28 range)
    '-y',
    str(output_path)
]
```

## Troubleshooting

### Common Issues

#### 1. FFmpeg Not Found
**Error**: `FFmpeg not found`
**Solution**: Install FFmpeg and add to PATH, or place in common locations:
- `C:\ffmpeg\bin\ffmpeg.exe`
- `C:\Program Files\ffmpeg\bin\ffmpeg.exe`

#### 2. Python Not Found
**Error**: `Python is not installed or not in PATH`
**Solution**: Install Python and ensure it's added to PATH during installation

#### 3. Permission Errors
**Error**: Access denied or permission errors
**Solution**: Run as Administrator or check file permissions

#### 4. Insufficient Disk Space
**Error**: Disk full or insufficient space
**Solution**: Ensure you have at least 1.5x the total video size available

#### 5. Video Processing Fails
**Error**: FFmpeg processing errors
**Solution**: Check the log file for specific error messages

### Log Files
- **`subtitle_embedding.log`**: Detailed processing log
- **Console Output**: Real-time progress and status

### Performance Tips
- Close other applications during processing
- Use SSD storage for faster I/O
- Ensure adequate RAM (8GB+ recommended)
- Process videos during off-peak hours

## Advanced Usage

### Custom Subtitle Styling
To customize subtitle appearance, modify the FFmpeg filter:
```python
# Basic subtitle embedding
'-vf', f'subtitles={subtitle_path}'

# Custom styling (example)
'-vf', f'subtitles={subtitle_path}:force_style=\'FontSize=24,PrimaryColour=&Hffffff&,OutlineColour=&H000000&,BorderStyle=3\''
```

### Batch Processing with Different Settings
Create multiple scripts for different quality settings:
```python
# High quality (slower)
'-crf', '18', '-preset', 'slow'

# Fast processing (lower quality)
'-crf', '28', '-preset', 'ultrafast'
```

## Future Upgrades

### Planned Features
- [ ] GUI interface for easier operation
- [ ] Subtitle styling customization options
- [ ] Progress bar with time estimates
- [ ] Support for more subtitle formats
- [ ] Batch processing with different quality presets
- [ ] Automatic backup of original files
- [ ] Integration with video editing workflows

### Enhancement Ideas
- [ ] Subtitle timing adjustment tools
- [ ] Multi-language subtitle support
- [ ] Video preview with embedded subtitles
- [ ] Cloud processing for large video collections
- [ ] Integration with video hosting platforms

## Support

### Getting Help
1. Check the log file for error details
2. Verify FFmpeg and Python installations
3. Ensure sufficient disk space and permissions
4. Check file naming conventions

### Reporting Issues
When reporting issues, include:
- Error messages from console/log
- FFmpeg and Python versions
- Operating system details
- Sample file names and sizes

## License

This project is provided as-is for educational and personal use. FFmpeg is licensed under LGPL/GPL.

## Acknowledgments

- FFmpeg project for video processing capabilities
- Python community for robust scripting platform
- Windows PowerShell for enhanced automation features


