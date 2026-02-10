# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Video preview before generation
- Batch processing for multiple songs
- Built-in LRC editor
- Animation effects and transitions
- Template system for different styles
- WebM and AVI export options
- Cloud rendering service
- Mobile app (Android/iOS)

## [1.0.0] - 2026-02-10

### Added
- 🎨 **PyQt6 GUI Application** - Beautiful desktop interface
  - Visual color pickers for text and highlights
  - File browsers with filters
  - Real-time progress updates
  - Background processing thread
  
- 📹 **Multiple Export Formats**
  - MP4 video (720p, 1080p, 4K, vertical)
  - MP3+G (CDG) for karaoke machines
  - Both formats simultaneously
  
- ✨ **Text Wrapping** - Automatic word wrapping for long lyrics
  - 10% margins on both sides
  - Multi-line support with proper spacing
  - Centered alignment per line
  
- ⚡ **Text Speed Control** - Adjustable highlight speed
  - Much Slower (0.5x)
  - Slower (0.75x)
  - Normal (1.0x)
  - Faster (1.25x)
  - Much Faster (1.5x)
  
- 🎨 **Customization Options**
  - Custom fonts (TrueType)
  - Adjustable font size (20-200)
  - Text and highlight colors
  - Green screen background
  - Multiple resolution presets
  - Frame rate control (24-120 fps)
  
- 🖥️ **Multiple Interfaces**
  - PyQt6 GUI application
  - Interactive CLI with prompts
  - Command-line script for automation
  - Standalone CDG generator
  
- 📦 **Packaging**
  - RPM spec file for Fedora/RHEL
  - Desktop entry file
  - setup.py for pip installation
  - Installation scripts
  
- 📚 **Documentation**
  - Comprehensive README
  - Installation guide
  - Usage examples
  - API documentation
  - Contributing guidelines
  
### Technical Details
- Python 3.8+ support
- MoviePy 2.x compatibility
- PyQt6 for native GUI
- Proper error handling
- Input validation
- Progress tracking
- Thread-safe operations

## [0.9.0] - 2026-02-09 (Beta)

### Added
- Basic MP4 video generation
- LRC file parsing
- Simple text rendering
- Audio synchronization
- Command-line interface

### Fixed
- Text bleeding off screen
- MoviePy 2.x compatibility issues
- Python closure variable capture
- Font loading on Linux

### Known Issues
- No text wrapping (fixed in 1.0.0)
- Single-line only (fixed in 1.0.0)
- No GUI (added in 1.0.0)

## [0.5.0] - 2026-02-08 (Alpha)

### Added
- Initial proof of concept
- LRC parsing functionality
- Basic MoviePy integration
- Simple karaoke effect

### Technical Debt
- Hardcoded values
- No error handling
- Limited customization
- No packaging

---

## Version Numbering

We use [Semantic Versioning](https://semver.org/):
- **MAJOR** version for incompatible API changes
- **MINOR** version for new functionality (backwards compatible)
- **PATCH** version for bug fixes (backwards compatible)

## Release Schedule

- **Major releases**: Quarterly (v1.0.0, v2.0.0, etc.)
- **Minor releases**: Monthly (v1.1.0, v1.2.0, etc.)
- **Patch releases**: As needed (v1.0.1, v1.0.2, etc.)

## Support Policy

- **Current version**: Full support
- **Previous minor**: Security fixes only
- **Older versions**: No support (upgrade recommended)

## Migration Guides

### Upgrading from 0.x to 1.0

**Breaking Changes:**
- Command-line arguments changed (see docs)
- Python 3.7 no longer supported (upgrade to 3.8+)

**Migration Steps:**
1. Update Python to 3.8+
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Update command-line scripts
4. Test with sample files

**What's New:**
- GUI application available!
- MP3+G export support
- Text wrapping enabled
- Speed control added

---

## Links

- [Repository](https://github.com/yourusername/lyrics-video-generator)
- [Issues](https://github.com/yourusername/lyrics-video-generator/issues)
- [Releases](https://github.com/yourusername/lyrics-video-generator/releases)
- [Documentation](https://github.com/yourusername/lyrics-video-generator/tree/main/docs)

[Unreleased]: https://github.com/yourusername/lyrics-video-generator/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/yourusername/lyrics-video-generator/releases/tag/v1.0.0
[0.9.0]: https://github.com/yourusername/lyrics-video-generator/releases/tag/v0.9.0
[0.5.0]: https://github.com/yourusername/lyrics-video-generator/releases/tag/v0.5.0
