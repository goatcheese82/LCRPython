# Lyrics Video Generator - PyQt6 GUI

A professional, native-looking GUI application for creating synchronized karaoke-style videos from LRC lyrics files and audio files.

Built with Python and PyQt6 for a beautiful, responsive desktop experience.

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![PyQt6](https://img.shields.io/badge/PyQt6-6.0%2B-green)
![License](https://img.shields.io/badge/license-MIT-blue)

## ✨ Features

- 🎨 **Professional Qt GUI** - Native look and feel on Linux
- 🎵 **LRC Support** - Parse and sync timestamped lyrics
- 🎬 **Multiple Formats** - MP3, FLAC, WAV, OGG audio support
- 📐 **Resolution Presets** - 720p, 1080p, 4K, vertical formats
- 🎨 **Visual Color Pickers** - Choose text and highlight colors
- ✏️ **Custom Fonts** - Use your own TrueType fonts
- 🟢 **Green Screen** - Built-in chroma key support
- ⚡ **Background Processing** - UI stays responsive during generation
- 📊 **Progress Updates** - Real-time status messages
- 💾 **Smart Defaults** - Auto-suggest output filenames
- 🐧 **Native Linux** - Integrates perfectly with desktop

## 📸 Screenshots

[Add screenshots here when available]

## 🚀 Quick Start

### Option 1: Run Without Installing (Fastest)

```bash
# Install dependencies
pip3 install --break-system-packages PyQt6 moviepy Pillow numpy

# Run directly
python3 lyrics_video_pyqt6.py
```

### Option 2: Install for Current User

```bash
make install-user
lyrics-video-generator-gui
```

### Option 3: Install System-Wide

```bash
sudo make install
lyrics-video-generator-gui
```

### Option 4: Install from RPM (Fedora/RHEL)

```bash
make rpm
sudo dnf install ./python3-lyrics-video-generator-*.rpm
```

## 📋 Requirements

### Runtime Requirements
- Python 3.8+
- PyQt6
- moviepy
- Pillow
- numpy
- ffmpeg

### Fedora/RHEL Installation

```bash
# Install system packages
sudo dnf install python3 python3-pip ffmpeg

# Enable RPM Fusion for ffmpeg
sudo dnf install https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm

# Install Python dependencies
pip3 install --break-system-packages PyQt6 moviepy Pillow numpy
```

### Ubuntu/Debian Installation

```bash
# Install system packages
sudo apt install python3 python3-pip ffmpeg

# Install Python dependencies
pip3 install PyQt6 moviepy Pillow numpy
```

## 🎯 Usage

### GUI Application

1. **Launch the application:**
   ```bash
   python3 lyrics_video_pyqt6.py
   ```
   Or if installed: `lyrics-video-generator-gui`

2. **Select Files:**
   - Click "Browse..." next to LRC File
   - Select your lyrics file (.lrc)
   - Click "Browse..." next to Audio File
   - Select your music (MP3/FLAC/WAV/OGG)
   - Choose output location

3. **Configure Settings:**
   - **Resolution**: Choose from presets (720p/1080p/4K/Vertical)
   - **Frame Rate**: Set FPS (30 recommended)
   - **Green Screen**: Enable for chroma keying
   - **Colors**: Click colored boxes to pick colors
   - **Font Size**: Adjust size (20-200)
   - **Custom Font**: Optionally select a .ttf file

4. **Generate:**
   - Click "🎬 Generate Video"
   - Monitor progress in status bar
   - Wait for completion message
   - Find your video at the output location!

### Command-Line Alternative

If you prefer command-line, use the original script:
```bash
python3 lyrics_audio_final.py song.lrc song.mp3 output.mp4
```

## 🛠️ Installation

### Method 1: pip install (Recommended for Development)

```bash
# Clone or download the repository
cd python-gui-package

# Install in development mode
pip3 install --break-system-packages -e .

# Run
lyrics-video-generator-gui
```

### Method 2: Direct Installation

```bash
# Install dependencies
make install-deps

# Install system-wide
sudo make install

# Or install for current user only
make install-user
```

### Method 3: Build and Install RPM

```bash
# Build RPM package
make rpm

# Install RPM
sudo dnf install ./python3-lyrics-video-generator-1.0.0-1.fc*.rpm

# Launch from application menu or command line
lyrics-video-generator-gui
```

## 📦 Package Contents

```
python-gui-package/
├── lyrics_video_pyqt6.py                    # Main GUI application
├── setup.py                                  # Python package setup
├── requirements.txt                          # Python dependencies
├── Makefile                                  # Build automation
├── python3-lyrics-video-generator.spec      # RPM spec file
├── lyrics-video-generator.desktop           # Desktop entry
├── README.md                                 # This file
└── LICENSE                                   # License file
```

## 🏗️ Building

### Build RPM Package

```bash
make rpm
```

Output: `python3-lyrics-video-generator-1.0.0-1.fc*.rpm`

### Create Source Distribution

```bash
python3 setup.py sdist
```

Output: `dist/lyrics-video-generator-1.0.0.tar.gz`

### Create Wheel Package

```bash
pip3 install wheel
python3 setup.py bdist_wheel
```

Output: `dist/lyrics_video_generator-1.0.0-py3-none-any.whl`

## 🧪 Development

### Running in Development Mode

```bash
# Install in editable mode
pip3 install --break-system-packages -e .

# Run
python3 lyrics_video_pyqt6.py

# Or
lyrics-video-generator-gui
```

### Code Structure

- **LyricsVideoGenerator** - Main window class
- **VideoGeneratorThread** - Background processing thread
- **ColorButton** - Custom color picker widget
- Video processing integrated directly (no subprocess)

### Adding Features

1. Edit `lyrics_video_pyqt6.py`
2. Test with `python3 lyrics_video_pyqt6.py`
3. Rebuild if needed: `make clean && make install-user`

## 🎨 Customization

### Default Settings

Edit `lyrics_video_pyqt6.py` to change defaults:

```python
# Line ~430 - Default resolution
self.resolution.setCurrentIndex(0)  # 0=720p, 1=1080p, 2=4K, 3=Vertical

# Line ~437 - Default FPS
self.fps.setValue(30)

# Line ~472 - Default font size
self.font_size.setValue(50)

# Line ~450 - Default colors
self.text_color = ColorButton("#FFFFFF")      # White
self.highlight_color = ColorButton("#FFC800")  # Yellow
```

### Styling

The application uses Qt's Fusion style with custom stylesheets. Edit the `init_ui()` method to customize appearance.

## 🐛 Troubleshooting

### "No module named 'PyQt6'"

Install PyQt6:
```bash
pip3 install --break-system-packages PyQt6
```

### "No module named 'moviepy'"

Install dependencies:
```bash
pip3 install --break-system-packages moviepy Pillow numpy
```

### "lyrics-video-generator-gui: command not found"

Add to PATH:
```bash
export PATH=$HOME/.local/bin:$PATH
```

Or use full path:
```bash
~/.local/bin/lyrics-video-generator-gui
```

### Window doesn't appear

Check if Qt platform plugin is installed:
```bash
sudo dnf install qt6-qtbase-gui
```

### Video generation fails

1. Check FFmpeg is installed: `ffmpeg -version`
2. Check all files exist and are readable
3. Check disk space for output file
4. Look for error message in terminal

### RPM build fails

Install build dependencies:
```bash
sudo dnf install python3-devel python3-setuptools rpm-build desktop-file-utils
```

## ⚡ Performance Tips

- **Lower resolution** = faster processing (720p vs 4K)
- **Lower FPS** = faster processing (30fps vs 60fps)
- **SSD** = significantly faster I/O than HDD
- **Close other apps** during rendering
- **Check CPU usage** - processing is CPU-intensive

## 📊 Comparison: Python GUI vs Go GUI

| Feature | Python/PyQt6 | Go/Fyne |
|---------|-------------|---------|
| Installation | `pip install` | Binary |
| Dependencies | Python + libs | Standalone |
| GUI Framework | Qt (mature) | Fyne (modern) |
| Look & Feel | Native Linux | Cross-platform |
| Video Processing | Direct (same language) | Subprocess call |
| Package Size | ~5MB + Python | ~30MB binary |
| Development Speed | Fast | Medium |
| **Best For** | **Linux users** | **Cross-platform** |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Credits

- **PyQt6** - Python bindings for Qt
- **MoviePy** - Video editing library
- **Pillow** - Image processing
- **FFmpeg** - Multimedia framework
- **NumPy** - Numerical computing

## 📞 Support

- **Issues**: Report on GitHub
- **Documentation**: See this README
- **Questions**: Open a discussion

## 🗺️ Roadmap

- [ ] Custom color presets
- [ ] Video preview before generation
- [ ] Batch processing multiple songs
- [ ] Built-in LRC editor
- [ ] Templates for different styles
- [ ] Export to different formats (WebM, AVI)
- [ ] Real-time preview
- [ ] Plugin system for effects

## 📝 Changelog

### v1.0.0 (2026-02-09)
- Initial release
- PyQt6 GUI with native look and feel
- Support for LRC lyrics files
- Multiple resolution options (720p, 1080p, 4K, Vertical)
- Visual color pickers for text and highlights
- Custom font support
- Green screen mode for chroma keying
- Background video processing
- Progress updates during generation
- Auto-suggest output filenames
- RPM packaging for Fedora/RHEL
- Desktop integration with .desktop file

---

**Made with ❤️ for music lovers and content creators**

🎵 Create beautiful lyric videos in minutes! 🎬
