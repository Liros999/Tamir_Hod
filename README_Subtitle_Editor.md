# Subtitle Editor Application - Tamir-Hod Project

A professional subtitle editing application with video preview capabilities, built with Python and Tkinter.

## 🚀 Features

### Core Functionality
- **Video Upload**: Support for multiple video formats (MP4, AVI, MOV, MKV, WMV, FLV)
- **Subtitle Management**: Load, edit, and save subtitle files (SRT, VTT, ASS, SSA)
- **Timeline Editing**: Visual timeline editor for precise subtitle timing
- **Video Preview**: Real-time preview with subtitle overlay
- **Export Capabilities**: Generate videos with embedded subtitles

### Professional UI
- **Modern Interface**: Clean, intuitive design with professional layout
- **Multi-Panel Layout**: Organized workspace with dedicated panels
- **Keyboard Shortcuts**: Efficient workflow with Ctrl+O, Ctrl+S, Ctrl+E, etc.
- **Status Tracking**: Real-time progress updates and status information

## 🏗️ Architecture

### Project Structure
```
Tamir-Hod/
├── src/                          # Source code
│   ├── core/                     # Core application logic
│   │   ├── application.py        # Main application class
│   │   ├── video_processor.py    # Video processing operations
│   │   ├── subtitle_editor.py    # Subtitle editing logic
│   │   ├── preview_player.py     # Video preview functionality
│   │   └── file_manager.py       # File operations
│   ├── ui/                       # User interface components
│   │   ├── main_window.py        # Main application window
│   │   ├── video_panel.py        # Video information display
│   │   ├── subtitle_panel.py     # Subtitle editing interface
│   │   ├── timeline_panel.py     # Timeline visualization
│   │   └── preview_panel.py      # Video preview interface
│   └── utils/                    # Utility modules
│       ├── logger.py             # Logging system
│       └── config.py             # Configuration management
├── tools/                        # External tools
│   └── ffmpeg-master-latest-win64-gpl/  # FFmpeg installation
├── assets/                       # Application assets
│   ├── icons/                    # Application icons
│   ├── styles/                   # UI styling
│   └── templates/                # Template files
├── config/                       # Configuration files
├── logs/                         # Application logs
├── tests/                        # Test suite
├── docs/                         # Documentation
├── main.py                       # Main application entry point
├── launch_subtitle_editor.py     # Simple launcher script
├── requirements.txt              # Python dependencies
└── README_Subtitle_Editor.md     # This file
```

### Design Patterns
- **MVC Architecture**: Separation of concerns between UI, logic, and data
- **Module System**: Organized, maintainable code structure
- **Configuration Management**: Centralized settings with defaults
- **Logging System**: Comprehensive logging with rotation
- **Error Handling**: Robust error handling and user feedback

## 🛠️ Installation

### Prerequisites
- **Python 3.6+** - [Download here](https://python.org)
- **FFmpeg** - Included in the `tools/` directory

### Setup Instructions

1. **Clone or Download** the project to your local machine
2. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Verify FFmpeg**: The application includes FFmpeg in the `tools/` directory
4. **Launch Application**:
   ```bash
   python launch_subtitle_editor.py
   ```

## 🎯 Usage

### Getting Started

1. **Launch the Application**:
   - Run `launch_subtitle_editor.py` or `main.py`
   - The application will open with a clean, professional interface

2. **Load Video**:
   - Click "Open Video" or use Ctrl+O
   - Select your video file (MP4, AVI, MOV, etc.)
   - Video information will be displayed in the left panel

3. **Load Subtitle**:
   - Click "Open Subtitle" or use Ctrl+S
   - Select your subtitle file (SRT, VTT, ASS, etc.)
   - Subtitle information will be displayed in the right panel

### Editing Subtitles

1. **Timeline Editor**:
   - Click "Timeline Editor" or use Ctrl+T
   - Visual timeline with subtitle markers
   - Drag and drop to adjust timing

2. **Subtitle Content**:
   - Edit subtitle text directly in the subtitle panel
   - Add new subtitles with "Add Subtitle"
   - Delete unwanted subtitles

3. **Preview**:
   - Click "Preview Player" or use Ctrl+P
   - Real-time preview with subtitle overlay
   - Test timing and positioning

### Export

1. **Save Subtitle**:
   - Click "Save Subtitle" or use Ctrl+S
   - Choose format (SRT, VTT, ASS)

2. **Export Video**:
   - Click "Export Video" or use Ctrl+E
   - Video will be processed with embedded subtitles
   - Progress bar shows export status

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|---------|
| `Ctrl+O` | Open Video |
| `Ctrl+S` | Save Subtitle |
| `Ctrl+E` | Export Video |
| `Ctrl+P` | Preview Player |
| `Ctrl+T` | Timeline Editor |

## 🔧 Configuration

### Application Settings
The application automatically creates a configuration file at `config/app_config.json` with these default settings:

```json
{
  "app": {
    "name": "Subtitle Editor",
    "version": "1.0.0",
    "window": {
      "width": 1400,
      "height": 900
    }
  },
  "video": {
    "supported_formats": [".mp4", ".avi", ".mov", ".mkv"],
    "max_file_size_mb": 2048
  },
  "subtitle": {
    "supported_formats": [".srt", ".vtt", ".ass", ".ssa"],
    "default_encoding": "utf-8"
  },
  "ffmpeg": {
    "path": "tools/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe",
    "timeout": 3600
  }
}
```

### Customization
- Edit `config/app_config.json` to modify settings
- Application automatically merges user settings with defaults
- Changes take effect on next application launch

## 📊 Supported Formats

### Video Formats
- **MP4** (H.264, H.265)
- **AVI** (various codecs)
- **MOV** (QuickTime)
- **MKV** (Matroska)
- **WMV** (Windows Media)
- **FLV** (Flash Video)

### Subtitle Formats
- **SRT** (SubRip)
- **VTT** (WebVTT)
- **ASS/SSA** (Advanced SubStation Alpha)

## 🚀 Performance

### Optimization Features
- **Efficient Processing**: Optimized FFmpeg commands for fast export
- **Memory Management**: Proper resource cleanup and management
- **Progress Tracking**: Real-time progress updates during long operations
- **Background Processing**: Non-blocking UI during video operations

### System Requirements
- **Minimum**: 4GB RAM, 2GB free disk space
- **Recommended**: 8GB+ RAM, SSD storage
- **OS Support**: Windows 10/11, macOS 10.14+, Linux

## 🐛 Troubleshooting

### Common Issues

#### FFmpeg Not Found
**Problem**: "FFmpeg not available" error
**Solution**: Ensure FFmpeg is in the `tools/` directory

#### Video Loading Fails
**Problem**: Video file cannot be loaded
**Solution**: Check file format support and file integrity

#### Subtitle Sync Issues
**Problem**: Subtitles out of sync with video
**Solution**: Use timeline editor to adjust timing

#### Export Fails
**Problem**: Video export fails
**Solution**: Check disk space and file permissions

### Log Files
- **Location**: `logs/` directory
- **Format**: Rotating log files with timestamps
- **Content**: Detailed application events and errors

## 🔮 Future Enhancements

### Planned Features
- [ ] **Advanced Timeline Editor**: Waveform visualization, multi-track editing
- [ ] **Subtitle Styling**: Font, color, and positioning controls
- [ ] **Batch Processing**: Process multiple videos simultaneously
- [ ] **Cloud Integration**: Upload/download from cloud services
- [ ] **AI Assistance**: Automatic subtitle generation and timing

### Enhancement Ideas
- [ ] **Multi-language Support**: Interface and subtitle language options
- [ ] **Plugin System**: Extensible architecture for custom features
- [ ] **Collaboration Tools**: Team editing and version control
- [ ] **Advanced Export**: Multiple output formats and quality presets

## 🤝 Contributing

### Development Setup
1. **Fork** the repository
2. **Create** a feature branch
3. **Implement** your changes
4. **Test** thoroughly
5. **Submit** a pull request

### Code Standards
- **Python PEP 8** compliance
- **Type Hints** for all functions
- **Comprehensive Documentation** with docstrings
- **Unit Tests** for all new features

## 📄 License

This project is provided as-is for educational and personal use. FFmpeg is licensed under LGPL/GPL.

## 🙏 Acknowledgments

- **FFmpeg Project** - Video processing capabilities
- **Python Community** - Robust development platform
- **Tkinter** - Cross-platform GUI framework
- **Open Source Contributors** - Community-driven development

## 📞 Support

### Getting Help
1. **Check Logs**: Review `logs/` directory for error details
2. **Documentation**: Refer to this README and inline code comments
3. **Configuration**: Verify settings in `config/app_config.json`
4. **Dependencies**: Ensure all requirements are installed

### Reporting Issues
When reporting issues, include:
- **Error Messages**: Complete error text from logs
- **System Information**: OS, Python version, available memory
- **Reproduction Steps**: Detailed steps to reproduce the issue
- **File Information**: Video/subtitle file formats and sizes

---

**Subtitle Editor Application** - Professional subtitle editing made simple and efficient.






