#!/usr/bin/env python3
"""
Setup script for Lyrics Video Generator
"""
from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text() if (this_directory / "README.md").exists() else ""

setup(
    name="lyrics-video-generator",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Create karaoke-style lyrics videos from LRC files",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/lyrics-video-generator",
    py_modules=["lyrics_video_pyqt6"],
    python_requires=">=3.8",
    install_requires=[
        "PyQt6>=6.0.0",
        "moviepy>=1.0.0",
        "Pillow>=9.0.0",
        "numpy>=1.20.0",
    ],
    entry_points={
        'console_scripts': [
            'lyrics-video-generator=lyrics_video_pyqt6:main',
        ],
        'gui_scripts': [
            'lyrics-video-generator-gui=lyrics_video_pyqt6:main',
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Multimedia :: Video",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: POSIX :: Linux",
        "Environment :: X11 Applications :: Qt",
    ],
    keywords="lyrics video karaoke lrc moviepy pyqt6 music",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/lyrics-video-generator/issues",
        "Source": "https://github.com/yourusername/lyrics-video-generator",
    },
)
