#!/bin/bash
# Simple installation script for Lyrics Video Generator

set -e

echo "=========================================="
echo "Lyrics Video Generator - Installation"
echo "=========================================="
echo ""

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: python3 is not installed."
    echo "Install with: sudo dnf install python3"
    exit 1
fi

echo "✓ Python3 found: $(python3 --version)"
echo ""

# Install dependencies
echo "📦 Installing Python dependencies..."
python3 -m pip install --break-system-packages PyQt6 moviepy Pillow numpy

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""
echo "=========================================="
echo "✅ INSTALLATION COMPLETE!"
echo "=========================================="
echo ""
echo "To run the application:"
echo "  python3 lyrics_video_pyqt6.py"
echo ""
echo "Or to install it permanently for your user:"
echo "  python3 setup.py install --user"
echo "  ~/.local/bin/lyrics-video-generator-gui"
echo ""
echo "Make sure ~/.local/bin is in your PATH:"
echo "  export PATH=\$HOME/.local/bin:\$PATH"
echo ""
