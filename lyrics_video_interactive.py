#!/usr/bin/env python3
"""
Interactive Lyrics Video Generator
Synchronized karaoke-style videos from LRC files and audio
"""
import re
import sys
import os
try:
    # Try moviepy 2.x imports
    from moviepy import *
except ImportError:
    # Fall back to moviepy 1.x imports
    from moviepy.editor import *
from PIL import Image, ImageDraw, ImageFont
import numpy as np

def parse_lrc(filepath):
    """Parse LRC file and return list of (timestamp_seconds, lyrics) tuples."""
    lyrics_data = []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            
            # Match timestamp pattern [MM:SS.ss]
            match = re.match(r'\[(\d+):(\d+\.\d+)\](.*)', line)
            if match:
                minutes = int(match.group(1))
                seconds = float(match.group(2))
                text = match.group(3).strip()
                
                total_seconds = minutes * 60 + seconds
                lyrics_data.append((total_seconds, text))
    
    return sorted(lyrics_data, key=lambda x: x[0])

def create_text_image(text, width, height, highlight_start=0, highlight_end=0, 
                      font_path=None, font_size=50, bg_color=(0, 0, 0), 
                      text_color=(255, 255, 255), highlight_color=(255, 200, 0)):
    """Create an image with text (RGB)."""
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Load font
    try:
        if font_path and os.path.exists(font_path):
            font = ImageFont.truetype(font_path, font_size)
        else:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    # Calculate text position (centered)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    
    # Draw each character with appropriate color
    current_x = x
    for i, char in enumerate(text):
        color = highlight_color if highlight_start <= i < highlight_end else text_color
        draw.text((current_x, y), char, font=font, fill=color)
        char_bbox = draw.textbbox((0, 0), char, font=font)
        char_width = char_bbox[2] - char_bbox[0]
        current_x += char_width
    
    return np.array(img)

def hex_to_rgb(hex_color):
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def get_file_path(prompt, must_exist=True):
    """Get a file path from user with validation."""
    while True:
        path = input(prompt).strip()
        
        # Remove quotes if user wrapped path in quotes
        if path.startswith('"') and path.endswith('"'):
            path = path[1:-1]
        elif path.startswith("'") and path.endswith("'"):
            path = path[1:-1]
        
        # Expand ~ for home directory
        path = os.path.expanduser(path)
        
        if must_exist and not os.path.exists(path):
            print(f"❌ Error: File not found: {path}")
            print("Please try again.\n")
            continue
        
        return path

def get_color(prompt, default_hex):
    """Get a color from user in hex format."""
    print(prompt)
    color_input = input(f"  (Press Enter for default: {default_hex}): ").strip()
    
    if not color_input:
        return hex_to_rgb(default_hex)
    
    try:
        return hex_to_rgb(color_input)
    except:
        print(f"⚠️  Invalid color format. Using default: {default_hex}")
        return hex_to_rgb(default_hex)

def get_yes_no(prompt, default=False):
    """Get yes/no input from user."""
    default_str = "Y/n" if default else "y/N"
    response = input(f"{prompt} [{default_str}]: ").strip().lower()
    
    if not response:
        return default
    
    return response in ['y', 'yes']

def create_lyrics_video_with_audio(lrc_file, audio_file, output_file, 
                                   width=1280, height=720, fps=30,
                                   font_path=None, font_size=50,
                                   text_color=(255, 255, 255),
                                   highlight_color=(255, 200, 0),
                                   bg_color=(0, 0, 0)):
    """Create video with synchronized highlighted lyrics combined with audio."""
    print(f"\n📄 Parsing LRC file: {os.path.basename(lrc_file)}")
    lyrics_data = parse_lrc(lrc_file)
    
    if not lyrics_data:
        print("❌ No lyrics found in LRC file!")
        return False
    
    print(f"🎵 Loading audio file: {os.path.basename(audio_file)}")
    try:
        audio = AudioFileClip(audio_file)
        total_duration = audio.duration
        print(f"⏱️  Audio duration: {int(total_duration // 60)}:{int(total_duration % 60):02d}")
    except Exception as e:
        print(f"❌ Error loading audio: {e}")
        return False
    
    bg_name = "green screen" if bg_color == (0, 255, 0) else "black"
    print(f"🎨 Background: {bg_name}")
    print(f"📹 Resolution: {width}x{height} at {fps}fps")
    print(f"📝 Processing {len(lyrics_data)} lyric lines...\n")
    
    clips = []
    
    for idx, (timestamp, text) in enumerate(lyrics_data):
        if not text:
            continue
        
        # Determine when this line ends
        if idx < len(lyrics_data) - 1:
            next_timestamp = lyrics_data[idx + 1][0]
        else:
            next_timestamp = total_duration
        
        line_duration = next_timestamp - timestamp
        
        # Create a factory function to properly capture variables
        def make_frame_factory(lyric_text, duration, bg, font_p, font_s, txt_color, hl_color):
            def make_frame(t):
                chars_highlighted = int((t / duration) * len(lyric_text))
                chars_highlighted = min(chars_highlighted, len(lyric_text))
                
                return create_text_image(
                    lyric_text, width, height, 
                    highlight_start=0, 
                    highlight_end=chars_highlighted,
                    font_path=font_p,
                    font_size=font_s,
                    bg_color=bg,
                    text_color=txt_color,
                    highlight_color=hl_color
                )
            return make_frame
        
        # Create clip for this line using the factory
        clip = VideoClip(
            make_frame_factory(text, line_duration, bg_color, font_path, font_size, text_color, highlight_color), 
            duration=line_duration
        )
        clip = clip.with_start(timestamp)
        clips.append(clip)
        
        # Progress indicator
        if (idx + 1) % 10 == 0 or idx == len(lyrics_data) - 1:
            print(f"  ✓ Processed {idx+1}/{len(lyrics_data)} lines")
    
    print("\n🎬 Compositing video...")
    final_video = CompositeVideoClip(clips, size=(width, height))
    final_video = final_video.with_duration(total_duration)
    final_video = final_video.with_audio(audio)
    
    print(f"💾 Writing video to {os.path.basename(output_file)}...")
    print("   This may take several minutes...\n")
    
    final_video.write_videofile(
        output_file, 
        fps=fps, 
        codec='libx264',
        audio_codec='aac',
        preset='medium',
        ffmpeg_params=['-pix_fmt', 'yuv420p']
    )
    
    print(f"\n✅ Done! Video saved to: {output_file}")
    return True

def print_header():
    """Print welcome header."""
    print("=" * 60)
    print("🎤 Interactive Lyrics Video Generator 🎬")
    print("=" * 60)
    print()

def main():
    """Main interactive function."""
    print_header()
    
    # Get input files
    print("📂 INPUT FILES")
    print("-" * 60)
    lrc_file = get_file_path("🎵 LRC lyrics file path: ", must_exist=True)
    audio_file = get_file_path("🎧 Audio file path (MP3/FLAC/WAV): ", must_exist=True)
    print()
    
    # Get output file
    print("📂 OUTPUT FILE")
    print("-" * 60)
    output_file = get_file_path("💾 Output video file path (e.g., output.mp4): ", must_exist=False)
    
    # Make sure it has .mp4 extension
    if not output_file.lower().endswith('.mp4'):
        output_file += '.mp4'
    print()
    
    # Video settings
    print("⚙️  VIDEO SETTINGS")
    print("-" * 60)
    
    # Resolution
    print("Resolution presets:")
    print("  1. 720p HD (1280x720) - Default")
    print("  2. 1080p Full HD (1920x1080)")
    print("  3. 4K UHD (3840x2160)")
    print("  4. Vertical/Stories (1080x1920)")
    print("  5. Custom")
    
    res_choice = input("Choose resolution [1-5] (1): ").strip() or "1"
    
    if res_choice == "2":
        width, height = 1920, 1080
    elif res_choice == "3":
        width, height = 3840, 2160
    elif res_choice == "4":
        width, height = 1080, 1920
    elif res_choice == "5":
        width = int(input("  Width: ").strip())
        height = int(input("  Height: ").strip())
    else:
        width, height = 1280, 720
    
    print(f"  ✓ Resolution: {width}x{height}")
    
    # FPS
    fps_input = input("Frame rate (30): ").strip()
    fps = int(fps_input) if fps_input else 30
    print(f"  ✓ FPS: {fps}")
    print()
    
    # Appearance settings
    print("🎨 APPEARANCE")
    print("-" * 60)
    
    # Background
    use_green_screen = get_yes_no("Use green screen background? (for chroma keying)", default=False)
    bg_color = (0, 255, 0) if use_green_screen else (0, 0, 0)
    print(f"  ✓ Background: {'Green screen (#00FF00)' if use_green_screen else 'Black'}")
    print()
    
    # Colors
    print("🎨 TEXT COLORS")
    print("   (Enter hex colors like #FFFFFF or press Enter for defaults)")
    print("-" * 60)
    text_color = get_color("Text color", "#FFFFFF")
    highlight_color = get_color("Highlight color", "#FFC800")
    print(f"  ✓ Colors configured")
    print()
    
    # Font settings
    print("✏️  FONT SETTINGS")
    print("-" * 60)
    use_custom_font = get_yes_no("Use custom font?", default=False)
    font_path = None
    
    if use_custom_font:
        font_path = get_file_path("Font file path (.ttf): ", must_exist=True)
    
    font_size_input = input("Font size (50): ").strip()
    font_size = int(font_size_input) if font_size_input else 50
    print(f"  ✓ Font size: {font_size}")
    print()
    
    # Confirmation
    print("=" * 60)
    print("📋 SUMMARY")
    print("-" * 60)
    print(f"LRC File:    {os.path.basename(lrc_file)}")
    print(f"Audio File:  {os.path.basename(audio_file)}")
    print(f"Output:      {os.path.basename(output_file)}")
    print(f"Resolution:  {width}x{height} @ {fps}fps")
    print(f"Background:  {'Green screen' if use_green_screen else 'Black'}")
    print(f"Font Size:   {font_size}")
    print("=" * 60)
    print()
    
    proceed = get_yes_no("Proceed with video generation?", default=True)
    
    if not proceed:
        print("\n❌ Cancelled by user.")
        return
    
    print()
    
    # Generate video
    success = create_lyrics_video_with_audio(
        lrc_file, audio_file, output_file,
        width=width, height=height, fps=fps,
        font_path=font_path, font_size=font_size,
        text_color=text_color,
        highlight_color=highlight_color,
        bg_color=bg_color
    )
    
    if success:
        print()
        print("=" * 60)
        print("🎉 SUCCESS!")
        print("=" * 60)
        if use_green_screen:
            print("💡 Tip: Use chroma key in your video editor to remove")
            print("   the green background (#00FF00)")
        print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Interrupted by user. Exiting...")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        sys.exit(1)
