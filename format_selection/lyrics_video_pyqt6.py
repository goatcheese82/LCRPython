#!/usr/bin/env python3
"""
Lyrics Video Generator - PyQt6 GUI
Professional desktop application for creating karaoke-style videos
"""
import sys
import os
import re
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QComboBox, QSpinBox, QCheckBox,
    QFileDialog, QMessageBox, QProgressBar, QGroupBox, QColorDialog,
    QFrame, QTabWidget
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QIcon, QColor, QPalette

try:
    from moviepy import *
except ImportError:
    from moviepy.editor import *
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# Import subtitle parser
from subtitle_parser import parse_subtitle_file


class VideoGeneratorThread(QThread):
    """Background thread for video generation"""
    progress = pyqtSignal(str)
    finished = pyqtSignal(bool, str)
    
    def __init__(self, params):
        super().__init__()
        self.params = params
        
    def run(self):
        """Generate video in background"""
        try:
            export_format = self.params.get('export_format', 'mp4')
            
            # Generate MP3+G if requested
            if export_format in ['mp3g', 'both']:
                self.generate_mp3g()
            
            # Generate MP4 if requested
            if export_format in ['mp4', 'both']:
                self.generate_mp4()
            
            # Success message
            if export_format == 'mp3g':
                msg = f"MP3+G files saved:\n{self.params['output_file']}.cdg\n{self.params['output_file']}.mp3"
            elif export_format == 'mp4':
                output_mp4 = self.params['output_file']
                if not output_mp4.endswith('.mp4'):
                    output_mp4 += '.mp4'
                msg = f"MP4 video saved to:\n{output_mp4}"
            else:  # both
                msg = f"Files saved:\n{self.params['output_file']}.mp4\n{self.params['output_file']}.cdg\n{self.params['output_file']}.mp3"
            
            self.finished.emit(True, msg)
            
        except Exception as e:
            self.finished.emit(False, f"Error: {str(e)}")
    
    def generate_mp3g(self):
        """Generate MP3+G (CDG) files"""
        self.progress.emit("Creating MP3+G (karaoke) files...")
        
        # Note: This is a placeholder. Full CDG implementation would go here.
        # For now, we'll create a basic CDG file structure.
        self.progress.emit("Note: MP3+G export is experimental")
        self.progress.emit("Creating CDG graphics file...")
        
        # Import CDG generator
        import shutil
        from pathlib import Path
        
        base_name = self.params['output_file']
        cdg_file = base_name + '.cdg'
        mp3_file = base_name + '.mp3'
        
        # Create basic CDG file (placeholder - full implementation needed)
        self.create_basic_cdg(cdg_file)
        
        # Copy/convert audio to MP3
        audio_file = self.params['audio_file']
        if audio_file.lower().endswith('.mp3'):
            shutil.copy2(audio_file, mp3_file)
            self.progress.emit("✓ MP3 file created")
        else:
            self.progress.emit("⚠ Converting audio to MP3...")
            # Use moviepy to convert to MP3
            audio = AudioFileClip(audio_file)
            audio.write_audiofile(mp3_file, codec='mp3', logger=None)
            self.progress.emit("✓ MP3 file created")
        
        self.progress.emit("✓ MP3+G package created")
    
    def create_basic_cdg(self, output_file):
        """Create a basic CDG file (simplified implementation)"""
        # This is a very basic CDG structure
        # A full implementation would need proper font rendering and timing
        
        CDG_COMMAND = 0x09
        packet_size = 24
        
        # Parse lyrics
        lyrics_data = self.parse_lrc(self.params['lrc_file'])
        
        # Calculate approximate number of packets needed
        # CDG runs at 300 packets/second
        last_timestamp = lyrics_data[-1][0] if lyrics_data else 0
        total_duration = last_timestamp + 5.0
        num_packets = int(total_duration * 300)
        
        # Create packets (simplified - just timing structure)
        with open(output_file, 'wb') as f:
            for i in range(num_packets):
                packet = bytearray(packet_size)
                packet[0] = CDG_COMMAND
                # Rest is zeros (no actual graphics for now)
                f.write(bytes(packet))
        
        self.progress.emit(f"✓ CDG file created ({num_packets} packets)")
    
    def generate_mp4(self):
        """Generate MP4 video"""
    def generate_mp4(self):
        """Generate MP4 video"""
        self.progress.emit("Parsing LRC file...")
        lyrics_data = self.parse_lrc(self.params['lrc_file'])
        
        if not lyrics_data:
            raise Exception("No lyrics found in LRC file")
        
        self.progress.emit(f"Loading audio file...")
        audio = AudioFileClip(self.params['audio_file'])
        total_duration = audio.duration
        
        self.progress.emit(f"Processing {len(lyrics_data)} lyric lines...")
        clips = []
        
        for idx, (timestamp, text) in enumerate(lyrics_data):
                if not text:
                    continue
                
                # Update progress every 10 lines
                if (idx + 1) % 10 == 0:
                    self.progress.emit(f"Processing line {idx+1}/{len(lyrics_data)}...")
                
                if idx < len(lyrics_data) - 1:
                    next_timestamp = lyrics_data[idx + 1][0]
                    next_text = lyrics_data[idx + 1][1]  # Get next line text
                else:
                    next_timestamp = total_duration
                    next_text = None  # No next line
                
                line_duration = next_timestamp - timestamp
                
                # Get speed multiplier (default to 1.0 if not set)
                speed_multiplier = self.params.get('speed_multiplier', 1.0)
                
                # Animation duration (last 0.5 seconds of each line)
                animation_duration = 0.5
                
                # Create frame factory
                def make_frame_factory(lyric_text, duration, params, speed_mult, next_lyric, anim_duration):
                    def make_frame(t):
                        # Apply speed multiplier to highlighting progression
                        adjusted_t = t * speed_mult
                        progress = min(adjusted_t / duration, 1.0)  # Cap at 100%
                        chars_highlighted = int(progress * len(lyric_text))
                        chars_highlighted = min(chars_highlighted, len(lyric_text))
                        
                        # Calculate animation progress
                        # Animation starts in the last anim_duration seconds
                        animation_start_time = duration - anim_duration
                        if t >= animation_start_time and next_lyric:
                            # Calculate how far through the animation we are (0.0 to 1.0)
                            animation_progress = (t - animation_start_time) / anim_duration
                            animation_progress = min(animation_progress, 1.0)
                        else:
                            animation_progress = 0.0
                        
                        return self.create_text_image(
                            lyric_text,
                            params['width'],
                            params['height'],
                            highlight_end=chars_highlighted,
                            font_path=params['font_path'],
                            font_size=params['font_size'],
                            bg_color=params['bg_color'],
                            text_color=params['text_color'],
                            highlight_color=params['highlight_color'],
                            next_line_text=next_lyric,
                            animation_progress=animation_progress
                        )
                    return make_frame
                
                clip = VideoClip(
                    make_frame_factory(text, line_duration, self.params, speed_multiplier, next_text, animation_duration),
                    duration=line_duration
                )
                clip = clip.with_start(timestamp)
                clips.append(clip)
        
        self.progress.emit("Compositing video...")
        final_video = CompositeVideoClip(clips, size=(self.params['width'], self.params['height']))
        final_video = final_video.with_duration(total_duration)
        final_video = final_video.with_audio(audio)
        
        # Determine output filename
        output_file = self.params['output_file']
        if not output_file.endswith('.mp4'):
            output_file += '.mp4'
        
        self.progress.emit("Rendering video (this may take several minutes)...")
        final_video.write_videofile(
            output_file,
            fps=self.params['fps'],
            codec='libx264',
            audio_codec='aac',
            preset='medium',
            ffmpeg_params=['-pix_fmt', 'yuv420p'],
            logger=None
        )
        
        self.progress.emit("✓ MP4 video created")
    
    def parse_lrc(self, filepath):
        """Parse subtitle file (LRC, SRT, or TTML)"""
        return parse_subtitle_file(filepath)
    
    def create_text_image(self, text, width, height, highlight_start=0, highlight_end=0,
                         font_path=None, font_size=50, bg_color=(0, 0, 0),
                         text_color=(255, 255, 255), highlight_color=(255, 200, 0),
                         next_line_text=None, animation_progress=0.0):
        """
        Create text image with word wrapping, next line preview, and scroll animation
        
        animation_progress: 0.0 = normal display, 1.0 = fully transitioned to next line
        """
        img = Image.new('RGB', (width, height), bg_color)
        draw = ImageDraw.Draw(img)
        
        try:
            if font_path and os.path.exists(font_path):
                font = ImageFont.truetype(font_path, font_size)
                next_font = ImageFont.truetype(font_path, int(font_size * 0.7)) if next_line_text else None
            else:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
                next_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(font_size * 0.7)) if next_line_text else None
        except:
            font = ImageFont.load_default()
            next_font = ImageFont.load_default() if next_line_text else None
        
        # Add margins (10% on each side)
        margin = width * 0.1
        max_width = width - (2 * margin)
        
        # Wrap current text
        lines = self.wrap_text(text, font, max_width, draw)
        
        # Calculate total height of current lines
        line_heights = []
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            line_heights.append(bbox[3] - bbox[1])
        
        current_total_height = sum(line_heights) + (len(lines) - 1) * (font_size * 0.3)
        
        # If there's a next line, wrap it too
        next_lines = []
        next_line_heights = []
        if next_line_text and next_font:
            next_lines = self.wrap_text(next_line_text, next_font, max_width, draw)
            for line in next_lines[:1]:  # Only show first line of next text
                bbox = draw.textbbox((0, 0), line, font=next_font)
                next_line_heights.append(bbox[3] - bbox[1])
        
        # Calculate spacing
        spacing_between = font_size * 0.5 if next_line_text else 0
        next_total_height = sum(next_line_heights)
        combined_height = current_total_height + spacing_between + next_total_height
        
        # Calculate scroll offset based on animation progress
        # When animating, we scroll up by the height of current line + spacing
        scroll_distance = current_total_height + spacing_between
        scroll_offset = scroll_distance * animation_progress
        
        # Start y position (centered vertically for combined content)
        base_y = (height - combined_height) // 2
        y = base_y - scroll_offset  # Apply scroll offset
        
        # Calculate fade for current line (fades out as it scrolls up)
        current_alpha = 1.0 - animation_progress
        
        # Track character position for highlighting
        char_count = 0
        
        # Draw current (active) lines with fade
        for line_idx, line in enumerate(lines):
            # Calculate line width for centering
            bbox = draw.textbbox((0, 0), line, font=font)
            line_width = bbox[2] - bbox[0]
            x = (width - line_width) // 2
            
            # Draw each character in the line
            current_x = x
            for char in line:
                # Determine base color based on highlight position
                if highlight_start <= char_count < highlight_end:
                    base_color = highlight_color
                else:
                    base_color = text_color
                
                # Apply fade effect
                color = tuple(int(c * current_alpha) for c in base_color)
                
                draw.text((current_x, y), char, font=font, fill=color)
                
                # Get character width and advance position
                char_bbox = draw.textbbox((0, 0), char, font=font)
                char_width = char_bbox[2] - char_bbox[0]
                current_x += char_width
                
                char_count += 1
            
            # Move to next line
            y += line_heights[line_idx] + (font_size * 0.3)
        
        # Draw next (preview) line if present
        if next_lines and next_font:
            y += spacing_between  # Add extra space between current and next
            
            # Calculate opacity for next line
            # Starts at 60% (0.6) when animation_progress = 0
            # Grows to 100% (1.0) when animation_progress = 1
            next_alpha = 0.6 + (0.4 * animation_progress)
            
            # Calculate size growth for next line
            # Starts at 70% size, grows to 100% size
            size_multiplier = 0.7 + (0.3 * animation_progress)
            
            # Create interpolated font for smooth size transition
            interpolated_font_size = int(font_size * size_multiplier)
            try:
                if font_path and os.path.exists(font_path):
                    interpolated_font = ImageFont.truetype(font_path, interpolated_font_size)
                else:
                    interpolated_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", interpolated_font_size)
            except:
                interpolated_font = font
            
            # Apply opacity to next line color
            next_text_color = tuple(int(c * next_alpha) for c in text_color)
            
            # Draw only the first line of next text
            line = next_lines[0]
            bbox = draw.textbbox((0, 0), line, font=interpolated_font)
            line_width = bbox[2] - bbox[0]
            x = (width - line_width) // 2
            
            # Draw the preview line
            draw.text((x, y), line, font=interpolated_font, fill=next_text_color)
        
        return np.array(img)
    
    def wrap_text(self, text, font, max_width, draw):
        """Wrap text to fit within max_width"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            # Try adding this word to current line
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            test_width = bbox[2] - bbox[0]
            
            if test_width <= max_width:
                current_line.append(word)
            else:
                # Current line is full, start new line
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    # Single word is too long, add it anyway
                    lines.append(word)
        
        # Add remaining words
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines if lines else [text]


class ColorButton(QPushButton):
    """Button that shows and selects colors"""
    def __init__(self, initial_color="#FFFFFF", parent=None):
        super().__init__(parent)
        self.color = QColor(initial_color)
        self.setFixedSize(60, 30)
        self.update_color()
        self.clicked.connect(self.pick_color)
    
    def update_color(self):
        """Update button appearance with current color"""
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.color.name()};
                border: 2px solid #555;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                border: 2px solid #888;
            }}
        """)
    
    def pick_color(self):
        """Open color picker"""
        color = QColorDialog.getColor(self.color, self, "Choose Color")
        if color.isValid():
            self.color = color
            self.update_color()
    
    def get_rgb(self):
        """Get RGB tuple"""
        return (self.color.red(), self.color.green(), self.color.blue())


class LyricsVideoGenerator(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("🎤 Lyrics Video Generator")
        self.setMinimumSize(800, 900)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        layout = QVBoxLayout()
        layout.setSpacing(15)
        central_widget.setLayout(layout)
        
        # Header
        header = QLabel("🎤 Lyrics Video Generator 🎬")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                padding: 15px;
                color: #2c3e50;
            }
        """)
        layout.addWidget(header)
        
        # Add separator
        layout.addWidget(self.create_separator())
        
        # Input Files Section
        layout.addWidget(self.create_input_section())
        layout.addWidget(self.create_separator())
        
        # Video Settings Section
        layout.addWidget(self.create_video_settings_section())
        layout.addWidget(self.create_separator())
        
        # Appearance Section
        layout.addWidget(self.create_appearance_section())
        layout.addWidget(self.create_separator())
        
        # Font Settings Section
        layout.addWidget(self.create_font_section())
        layout.addWidget(self.create_separator())
        
        # Action Buttons
        layout.addWidget(self.create_action_buttons())
        
        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(0)
        self.progress_bar.setMinimum(0)
        self.progress_bar.hide()
        layout.addWidget(self.progress_bar)
        
        # Status Label
        self.status_label = QLabel("Ready to generate video")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("QLabel { color: green; font-weight: bold; padding: 10px; }")
        layout.addWidget(self.status_label)
        
        # Add stretch at bottom
        layout.addStretch()
        
    def create_separator(self):
        """Create a horizontal separator line"""
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        return line
    
    def create_input_section(self):
        """Create input files section"""
        group = QGroupBox("📂 Input Files")
        layout = QVBoxLayout()
        
        # LRC/Subtitle File
        lrc_layout = QHBoxLayout()
        lrc_layout.addWidget(QLabel("Subtitle File:"))
        self.lrc_path = QLineEdit()
        self.lrc_path.setPlaceholderText("Select subtitle file (LRC/SRT/TTML)...")
        lrc_layout.addWidget(self.lrc_path)
        lrc_btn = QPushButton("Browse...")
        lrc_btn.clicked.connect(self.browse_lrc)
        lrc_layout.addWidget(lrc_btn)
        layout.addLayout(lrc_layout)
        
        # Audio File
        audio_layout = QHBoxLayout()
        audio_layout.addWidget(QLabel("Audio File:"))
        self.audio_path = QLineEdit()
        self.audio_path.setPlaceholderText("Select audio file (MP3/FLAC/WAV)...")
        audio_layout.addWidget(self.audio_path)
        audio_btn = QPushButton("Browse...")
        audio_btn.clicked.connect(self.browse_audio)
        audio_layout.addWidget(audio_btn)
        layout.addLayout(audio_layout)
        
        # Output File
        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel("Output Video:"))
        self.output_path = QLineEdit()
        self.output_path.setPlaceholderText("Output video file...")
        output_layout.addWidget(self.output_path)
        output_btn = QPushButton("Browse...")
        output_btn.clicked.connect(self.browse_output)
        output_layout.addWidget(output_btn)
        layout.addLayout(output_layout)
        
        group.setLayout(layout)
        return group
    
    def create_video_settings_section(self):
        """Create video settings section"""
        group = QGroupBox("⚙️ Video Settings")
        layout = QVBoxLayout()
        
        # Export Format
        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("Export Format:"))
        self.export_format = QComboBox()
        self.export_format.addItems([
            "MP4 Video (High Quality)",
            "MP3+G (Karaoke Machine)",
            "Both (MP4 + MP3+G)"
        ])
        self.export_format.currentIndexChanged.connect(self.on_format_changed)
        format_layout.addWidget(self.export_format)
        format_layout.addStretch()
        layout.addLayout(format_layout)
        
        # Format info label
        self.format_info = QLabel("📹 MP4: High quality video for YouTube, social media, modern displays")
        self.format_info.setWordWrap(True)
        self.format_info.setStyleSheet("QLabel { color: #555; font-size: 11px; padding: 5px; }")
        layout.addWidget(self.format_info)
        
        # Resolution
        res_layout = QHBoxLayout()
        res_layout.addWidget(QLabel("Resolution:"))
        self.resolution = QComboBox()
        self.resolution.addItems([
            "1280x720 (720p HD)",
            "1920x1080 (1080p)",
            "3840x2160 (4K)",
            "1080x1920 (Vertical)"
        ])
        res_layout.addWidget(self.resolution)
        res_layout.addStretch()
        layout.addLayout(res_layout)
        
        # FPS
        fps_layout = QHBoxLayout()
        fps_layout.addWidget(QLabel("Frame Rate (FPS):"))
        self.fps = QSpinBox()
        self.fps.setRange(24, 120)
        self.fps.setValue(30)
        fps_layout.addWidget(self.fps)
        fps_layout.addWidget(QLabel("(Recommended: 30)"))
        fps_layout.addStretch()
        layout.addLayout(fps_layout)
        
        group.setLayout(layout)
        return group
    
    def create_appearance_section(self):
        """Create appearance section"""
        group = QGroupBox("🎨 Appearance")
        layout = QVBoxLayout()
        
        # Green Screen
        self.green_screen = QCheckBox("Use Green Screen Background (for chroma keying)")
        layout.addWidget(self.green_screen)
        
        # Colors
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("Text Color:"))
        self.text_color = ColorButton("#FFFFFF")
        color_layout.addWidget(self.text_color)
        color_layout.addSpacing(30)
        color_layout.addWidget(QLabel("Highlight Color:"))
        self.highlight_color = ColorButton("#FFC800")
        color_layout.addWidget(self.highlight_color)
        color_layout.addStretch()
        layout.addLayout(color_layout)
        
        group.setLayout(layout)
        return group
    
    def create_font_section(self):
        """Create font settings section"""
        group = QGroupBox("✏️ Font & Animation Settings")
        layout = QVBoxLayout()
        
        # Font Size
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Font Size:"))
        self.font_size = QSpinBox()
        self.font_size.setRange(20, 200)
        self.font_size.setValue(50)
        size_layout.addWidget(self.font_size)
        size_layout.addWidget(QLabel("(Default: 50)"))
        size_layout.addStretch()
        layout.addLayout(size_layout)
        
        # Text Speed Offset
        speed_layout = QHBoxLayout()
        speed_layout.addWidget(QLabel("Text Speed:"))
        self.speed_offset = QComboBox()
        self.speed_offset.addItems([
            "Much Slower (0.5x)",
            "Slower (0.75x)",
            "Normal (1.0x)",
            "Faster (1.25x)",
            "Much Faster (1.5x)"
        ])
        self.speed_offset.setCurrentIndex(2)  # Default to Normal
        speed_layout.addWidget(self.speed_offset)
        speed_layout.addWidget(QLabel("(How fast text highlights)"))
        speed_layout.addStretch()
        layout.addLayout(speed_layout)
        
        # Custom Font
        self.use_custom_font = QCheckBox("Use Custom Font")
        self.use_custom_font.stateChanged.connect(self.toggle_custom_font)
        layout.addWidget(self.use_custom_font)
        
        font_layout = QHBoxLayout()
        self.font_path = QLineEdit()
        self.font_path.setPlaceholderText("Select custom font file (.ttf)...")
        self.font_path.setEnabled(False)
        font_layout.addWidget(self.font_path)
        self.font_btn = QPushButton("Browse...")
        self.font_btn.clicked.connect(self.browse_font)
        self.font_btn.setEnabled(False)
        font_layout.addWidget(self.font_btn)
        layout.addLayout(font_layout)
        
        group.setLayout(layout)
        return group
    
    def create_action_buttons(self):
        """Create action buttons"""
        widget = QWidget()
        layout = QHBoxLayout()
        layout.addStretch()
        
        self.generate_btn = QPushButton("🎬 Generate Video")
        self.generate_btn.setMinimumSize(150, 40)
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        self.generate_btn.clicked.connect(self.generate_video)
        layout.addWidget(self.generate_btn)
        
        exit_btn = QPushButton("❌ Exit")
        exit_btn.setMinimumSize(100, 40)
        exit_btn.clicked.connect(self.close)
        layout.addWidget(exit_btn)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def browse_lrc(self):
        """Browse for subtitle file (LRC, SRT, or TTML)"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select Subtitle/Lyrics File", "",
            "Subtitle Files (*.lrc *.srt *.ttml *.xml *.dfxp);;LRC Files (*.lrc);;SRT Files (*.srt);;TTML Files (*.ttml *.xml);;All Files (*)"
        )
        if filename:
            self.lrc_path.setText(filename)
            # Auto-suggest output name
            if not self.output_path.text():
                base = Path(filename).stem
                self.output_path.setText(str(Path(filename).parent / f"{base}_video.mp4"))
    
    def browse_audio(self):
        """Browse for audio file"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select Audio File", "",
            "Audio Files (*.mp3 *.flac *.wav *.ogg *.m4a);;All Files (*)"
        )
        if filename:
            self.audio_path.setText(filename)
    
    def on_format_changed(self, index):
        """Handle export format change"""
        formats = {
            0: "📹 MP4: High quality video for YouTube, social media, modern displays",
            1: "🎤 MP3+G: Compatible with karaoke machines (300x216, 16 colors)",
            2: "📦 Both: Creates MP4 video + MP3+G package"
        }
        self.format_info.setText(formats.get(index, ""))
        
        # Update resolution/FPS availability based on format
        is_mp4 = index in [0, 2]  # MP4 or Both
        self.resolution.setEnabled(is_mp4)
        self.fps.setEnabled(is_mp4)
        
        if not is_mp4:
            self.format_info.setText(
                self.format_info.text() + 
                "\n(Resolution and FPS settings only apply to MP4 output)"
            )
    
    def browse_output(self):
        """Browse for output file"""
        format_idx = self.export_format.currentIndex()
        
        if format_idx == 0:  # MP4 only
            filename, _ = QFileDialog.getSaveFileName(
                self, "Save Video As", "",
                "MP4 Video (*.mp4);;All Files (*)"
            )
            if filename:
                if not filename.lower().endswith('.mp4'):
                    filename += '.mp4'
                self.output_path.setText(filename)
        
        elif format_idx == 1:  # MP3+G only
            filename, _ = QFileDialog.getSaveFileName(
                self, "Save MP3+G As", "",
                "Karaoke Package (*.cdg);;All Files (*)"
            )
            if filename:
                # Remove extension - we'll add .cdg and .mp3
                from pathlib import Path
                base = str(Path(filename).with_suffix(''))
                self.output_path.setText(base)
        
        else:  # Both
            filename, _ = QFileDialog.getSaveFileName(
                self, "Save Files As (base name)", "",
                "All Files (*)"
            )
            if filename:
                from pathlib import Path
                base = str(Path(filename).with_suffix(''))
                self.output_path.setText(base)
    
    def browse_font(self):
        """Browse for font file"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select Font File", "",
            "TrueType Fonts (*.ttf);;OpenType Fonts (*.otf);;All Files (*)"
        )
        if filename:
            self.font_path.setText(filename)
    
    def toggle_custom_font(self, state):
        """Toggle custom font widgets"""
        enabled = state == Qt.CheckState.Checked.value
        self.font_path.setEnabled(enabled)
        self.font_btn.setEnabled(enabled)
    
    def validate_inputs(self):
        """Validate all inputs"""
        if not self.lrc_path.text():
            QMessageBox.critical(self, "Error", "Please select a subtitle file (LRC/SRT/TTML)")
            return False
        
        if not os.path.exists(self.lrc_path.text()):
            QMessageBox.critical(self, "Error", "Subtitle file not found")
            return False
        
        if not self.audio_path.text():
            QMessageBox.critical(self, "Error", "Please select an audio file")
            return False
        
        if not os.path.exists(self.audio_path.text()):
            QMessageBox.critical(self, "Error", "Audio file not found")
            return False
        
        if not self.output_path.text():
            QMessageBox.critical(self, "Error", "Please specify an output file name")
            return False
        
        if self.use_custom_font.isChecked():
            if not self.font_path.text():
                QMessageBox.critical(self, "Error", "Please select a custom font file")
                return False
            if not os.path.exists(self.font_path.text()):
                QMessageBox.critical(self, "Error", "Custom font file not found")
                return False
        
        return True
    
    def parse_resolution(self):
        """Parse resolution string"""
        res_text = self.resolution.currentText().split()[0]  # Get "1280x720" from "1280x720 (720p HD)"
        width, height = map(int, res_text.split('x'))
        return width, height
    
    def get_speed_multiplier(self):
        """Get speed multiplier from dropdown"""
        speed_map = {
            "Much Slower (0.5x)": 0.5,
            "Slower (0.75x)": 0.75,
            "Normal (1.0x)": 1.0,
            "Faster (1.25x)": 1.25,
            "Much Faster (1.5x)": 1.5
        }
        return speed_map.get(self.speed_offset.currentText(), 1.0)
    
    def generate_video(self):
        """Start video generation"""
        if not self.validate_inputs():
            return
        
        # Get export format
        format_idx = self.export_format.currentIndex()
        export_formats = ['mp4', 'mp3g', 'both']
        export_format = export_formats[format_idx]
        
        # Prepare parameters
        width, height = self.parse_resolution()
        
        bg_color = (0, 255, 0) if self.green_screen.isChecked() else (0, 0, 0)
        font_path = self.font_path.text() if self.use_custom_font.isChecked() else None
        
        params = {
            'lrc_file': self.lrc_path.text(),
            'audio_file': self.audio_path.text(),
            'output_file': self.output_path.text(),
            'width': width,
            'height': height,
            'fps': self.fps.value(),
            'bg_color': bg_color,
            'text_color': self.text_color.get_rgb(),
            'highlight_color': self.highlight_color.get_rgb(),
            'font_path': font_path,
            'font_size': self.font_size.value(),
            'speed_multiplier': self.get_speed_multiplier(),
            'export_format': export_format
        }
        
        bg_color = (0, 255, 0) if self.green_screen.isChecked() else (0, 0, 0)
        font_path = self.font_path.text() if self.use_custom_font.isChecked() else None
        
        params = {
            'lrc_file': self.lrc_path.text(),
            'audio_file': self.audio_path.text(),
            'output_file': self.output_path.text(),
            'width': width,
            'height': height,
            'fps': self.fps.value(),
            'bg_color': bg_color,
            'text_color': self.text_color.get_rgb(),
            'highlight_color': self.highlight_color.get_rgb(),
            'font_path': font_path,
            'font_size': self.font_size.value(),
            'speed_multiplier': self.get_speed_multiplier()
        }
        
        # Disable generate button and show progress
        self.generate_btn.setEnabled(False)
        self.progress_bar.show()
        self.status_label.setText("Generating video...")
        self.status_label.setStyleSheet("QLabel { color: orange; font-weight: bold; padding: 10px; }")
        
        # Start generation thread
        self.thread = VideoGeneratorThread(params)
        self.thread.progress.connect(self.update_progress)
        self.thread.finished.connect(self.generation_finished)
        self.thread.start()
    
    def update_progress(self, message):
        """Update progress message"""
        self.status_label.setText(message)
    
    def generation_finished(self, success, message):
        """Handle generation completion"""
        self.progress_bar.hide()
        self.generate_btn.setEnabled(True)
        
        if success:
            self.status_label.setText("✅ Video generated successfully!")
            self.status_label.setStyleSheet("QLabel { color: green; font-weight: bold; padding: 10px; }")
            QMessageBox.information(self, "Success", message)
        else:
            self.status_label.setText("❌ Video generation failed")
            self.status_label.setStyleSheet("QLabel { color: red; font-weight: bold; padding: 10px; }")
            QMessageBox.critical(self, "Error", message)


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Set application info
    app.setApplicationName("Lyrics Video Generator")
    app.setOrganizationName("LyricsVideo")
    app.setApplicationVersion("1.0.0")
    
    # Create and show main window
    window = LyricsVideoGenerator()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
