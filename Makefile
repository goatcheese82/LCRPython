# Makefile for Lyrics Video Generator (Python/PyQt6)

APP_NAME = lyrics-video-generator
VERSION = 1.0.0
PYTHON = python3

.PHONY: all install install-deps install-user uninstall clean rpm help run

all: help

# Install dependencies
install-deps:
	@echo "Installing Python dependencies..."
	$(PYTHON) -m pip install --break-system-packages -r requirements.txt
	@echo "✓ Dependencies installed"

# Install system-wide (requires root)
install: install-deps
	@echo "Installing $(APP_NAME) system-wide..."
	$(PYTHON) setup.py install
	@echo "✓ Installation complete"

# Install for current user only (no root required)
install-user: install-deps
	@echo "Installing $(APP_NAME) for current user..."
	$(PYTHON) setup.py install --user
	@echo "✓ Installation complete"
	@echo ""
	@echo "Make sure ~/.local/bin is in your PATH:"
	@echo "  export PATH=\$$HOME/.local/bin:\$$PATH"

# Run without installing
run:
	@echo "Running $(APP_NAME)..."
	$(PYTHON) lyrics_video_pyqt6.py

# Uninstall
uninstall:
	@echo "Uninstalling $(APP_NAME)..."
	$(PYTHON) -m pip uninstall -y lyrics-video-generator
	@echo "✓ Uninstall complete"

# Clean build artifacts
clean:
	@echo "Cleaning build artifacts..."
	rm -rf build/ dist/ *.egg-info __pycache__/ *.pyc
	rm -rf rpmbuild/ *.rpm *.tar.gz
	@echo "✓ Clean complete"

# Build RPM package
rpm: clean
	@echo "Building RPM package..."
	mkdir -p rpmbuild/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
	# Create source tarball
	mkdir -p lyrics-video-generator-$(VERSION)
	cp lyrics_video_pyqt6.py setup.py requirements.txt README.md LICENSE lyrics-video-generator.desktop lyrics-video-generator-$(VERSION)/
	tar -czf rpmbuild/SOURCES/lyrics-video-generator-$(VERSION).tar.gz lyrics-video-generator-$(VERSION)
	rm -rf lyrics-video-generator-$(VERSION)
	# Build RPM
	rpmbuild -ba python3-lyrics-video-generator.spec --define "_topdir $(PWD)/rpmbuild"
	cp rpmbuild/RPMS/noarch/*.rpm .
	@echo "✓ RPM package built: $(shell ls *.rpm)"

# Show help
help:
	@echo "Lyrics Video Generator - Python/PyQt6 Package"
	@echo ""
	@echo "Available targets:"
	@echo "  make install-deps   - Install Python dependencies"
	@echo "  make install        - Install system-wide (requires sudo)"
	@echo "  make install-user   - Install for current user only"
	@echo "  make run            - Run without installing"
	@echo "  make uninstall      - Uninstall the application"
	@echo "  make clean          - Clean build artifacts"
	@echo "  make rpm            - Build RPM package"
	@echo "  make help           - Show this help message"
	@echo ""
	@echo "Quick start:"
	@echo "  1. make install-deps"
	@echo "  2. make run"
	@echo ""
	@echo "Or install permanently:"
	@echo "  sudo make install"
