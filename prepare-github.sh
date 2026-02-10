#!/bin/bash
# GitHub Repository Preparation Script
# Run this before pushing to GitHub

set -e

echo "=========================================="
echo "GitHub Repository Preparation"
echo "=========================================="
echo ""

# Check if we're in the right directory
if [ ! -f "lyrics_video_pyqt6.py" ]; then
    echo "❌ Error: Run this script from the project root directory"
    exit 1
fi

echo "✓ Current directory confirmed"
echo ""

# Initialize git if not already done
if [ ! -d ".git" ]; then
    echo "📦 Initializing git repository..."
    git init
    echo "✓ Git repository initialized"
else
    echo "✓ Git repository exists"
fi

# Create necessary directories
echo ""
echo "📁 Creating directory structure..."
mkdir -p docs examples scripts .github/workflows .github/ISSUE_TEMPLATE
echo "✓ Directories created"

# Check for required files
echo ""
echo "🔍 Checking for required files..."

REQUIRED_FILES=(
    "README.md"
    "LICENSE"
    "CONTRIBUTING.md"
    "CHANGELOG.md"
    ".gitignore"
    "requirements.txt"
    "setup.py"
)

MISSING_FILES=()

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✓ $file"
    else
        echo "  ✗ $file (missing)"
        MISSING_FILES+=("$file")
    fi
done

if [ ${#MISSING_FILES[@]} -ne 0 ]; then
    echo ""
    echo "⚠️  Missing files detected:"
    printf '  - %s\n' "${MISSING_FILES[@]}"
    echo ""
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Aborted."
        exit 1
    fi
fi

# Verify main scripts exist
echo ""
echo "🔍 Checking main scripts..."

MAIN_SCRIPTS=(
    "lyrics_video_pyqt6.py"
    "lyrics_audio_final.py"
    "lyrics_video_interactive.py"
    "cdg_generator.py"
)

for script in "${MAIN_SCRIPTS[@]}"; do
    if [ -f "$script" ]; then
        echo "  ✓ $script"
        chmod +x "$script"
    else
        echo "  ✗ $script (missing - this is critical!)"
    fi
done

# Create .gitattributes for better diffs
echo ""
echo "📝 Creating .gitattributes..."
cat > .gitattributes << 'EOF'
# Auto detect text files and normalize line endings
* text=auto

# Python files
*.py text eol=lf
*.pyw text eol=lf

# Shell scripts
*.sh text eol=lf

# Documentation
*.md text eol=lf
*.txt text eol=lf

# Binary files
*.mp4 binary
*.mp3 binary
*.flac binary
*.cdg binary
*.png binary
*.jpg binary
*.jpeg binary
EOF
echo "✓ .gitattributes created"

# Create example LRC file if it doesn't exist
echo ""
echo "📝 Creating example files..."

if [ ! -f "examples/sample.lrc" ]; then
    mkdir -p examples
    cat > examples/sample.lrc << 'EOF'
[00:00.00]Sample Lyrics File
[00:03.50]This is an example of LRC format
[00:07.20]Each line has a timestamp
[00:11.00]Use this to test the application
[00:15.50]Create your own LRC files
[00:19.00]Or download them from the internet
[00:23.50]Enjoy making karaoke videos!
EOF
    echo "✓ examples/sample.lrc created"
else
    echo "✓ examples/sample.lrc exists"
fi

# Create examples README
if [ ! -f "examples/README.md" ]; then
    cat > examples/README.md << 'EOF'
# Example Files

This directory contains sample files for testing the application.

## sample.lrc

A basic LRC file demonstrating the format. Use this to test the application without needing your own files.

## Usage

```bash
# You'll need to provide your own audio file
python3 lyrics_video_pyqt6.py
# Then select examples/sample.lrc and your audio file
```

## Creating Your Own LRC Files

Use online tools like:
- [LRC Maker](https://lrcmaker.com/)
- [LRC Generator](https://lrc-generator.github.io/)

Or edit manually following the format:
```
[MM:SS.ss]Lyric text here
```
EOF
    echo "✓ examples/README.md created"
fi

# Display git status
echo ""
echo "📊 Git Status:"
git status --short

# Summary
echo ""
echo "=========================================="
echo "✅ Repository Preparation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Review files: git status"
echo "  2. Stage files: git add ."
echo "  3. Commit: git commit -m 'Initial commit'"
echo "  4. Add remote: git remote add origin <your-repo-url>"
echo "  5. Push: git push -u origin main"
echo ""
echo "GitHub repository URL:"
echo "  https://github.com/yourusername/lyrics-video-generator"
echo ""
echo "Don't forget to:"
echo "  - Update URLs in README.md with your actual GitHub username"
echo "  - Add your email in CONTRIBUTING.md"
echo "  - Create a LICENSE file if you haven't"
echo "  - Add screenshots to docs/ directory"
echo ""
