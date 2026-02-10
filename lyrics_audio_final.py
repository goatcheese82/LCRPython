#!/usr/bin/env python3
"""
Generate an MP4 video with synchronized highlighted lyrics from an LRC file,
combined with audio (MP3/FLAC), with green screen option for transparency.
"""
import re
import sys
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
                      font_size=50, bg_color=(0, 0, 0), text_color=(255, 255, 255),
                      highlight_color=(255, 200, 0)):
    """Create an image with text on solid background (RGB)."""
    # Create image with RGB
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Try to use a nice font, fall back to default if not available
    try:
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

def create_lyrics_video_with_audio(lrc_file, audio_file, output_file, 
                                   width=1280, height=720, fps=30,
                                   green_screen=False):
    """Create video with synchronized highlighted lyrics combined with audio."""
    print(f"Parsing LRC file: {lrc_file}")
    lyrics_data = parse_lrc(lrc_file)
    
    if not lyrics_data:
        print("No lyrics found in LRC file!")
        return
    
    print(f"Loading audio file: {audio_file}")
    try:
        audio = AudioFileClip(audio_file)
        total_duration = audio.duration
        print(f"Audio duration: {total_duration:.2f} seconds")
    except Exception as e:
        print(f"Error loading audio: {e}")
        return
    
    # Choose background color
    if green_screen:
        bg_color = (0, 255, 0)  # Bright green for chroma keying
        print("Using green screen background (#00FF00) - key this out in your video editor")
    else:
        bg_color = (0, 0, 0)  # Black
        print("Using black background")
    
    print(f"Creating video with {len(lyrics_data)} lyric lines")
    print(f"Resolution: {width}x{height} at {fps}fps")
    
    clips = []
    
    for idx, (timestamp, text) in enumerate(lyrics_data):
        if not text:
            continue
        
        # Determine when this line ends (next timestamp or end of audio)
        if idx < len(lyrics_data) - 1:
            next_timestamp = lyrics_data[idx + 1][0]
        else:
            next_timestamp = total_duration
        
        line_duration = next_timestamp - timestamp
        
        # Create a factory function to properly capture variables
        def make_frame_factory(lyric_text, duration, bg):
            def make_frame(t):
                # Calculate how many characters should be highlighted at time t
                chars_highlighted = int((t / duration) * len(lyric_text))
                chars_highlighted = min(chars_highlighted, len(lyric_text))
                
                return create_text_image(
                    lyric_text, width, height, 
                    highlight_start=0, 
                    highlight_end=chars_highlighted,
                    font_size=50,
                    bg_color=bg,
                    text_color=(255, 255, 255),      # White text
                    highlight_color=(255, 200, 0)     # Yellow highlight
                )
            return make_frame
        
        # Create clip for this line using the factory
        clip = VideoClip(make_frame_factory(text, line_duration, bg_color), duration=line_duration)
        clip = clip.with_start(timestamp)
        clips.append(clip)
        
        print(f"  Line {idx+1}/{len(lyrics_data)}: '{text[:50]}...' at {timestamp:.2f}s")
    
    print("\nCompositing video...")
    final_video = CompositeVideoClip(clips, size=(width, height))
    final_video = final_video.with_duration(total_duration)
    final_video = final_video.with_audio(audio)
    
    print(f"Writing video to {output_file}...")
    final_video.write_videofile(
        output_file, 
        fps=fps, 
        codec='libx264',
        audio_codec='aac',
        preset='medium',
        ffmpeg_params=['-pix_fmt', 'yuv420p']
    )
    
    print(f"\nDone! Video saved to: {output_file}")
    if green_screen:
        print("To use this video: Import into your video editor and apply chroma key to remove green (#00FF00)")

def main():
    """Main function with example usage."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Create karaoke-style video from LRC file and audio')
    parser.add_argument('lrc_file', help='Path to LRC file')
    parser.add_argument('audio_file', help='Path to audio file (MP3/FLAC)')
    parser.add_argument('output_file', help='Path to output MP4 file')
    parser.add_argument('--width', type=int, default=1280, help='Video width (default: 1280)')
    parser.add_argument('--height', type=int, default=720, help='Video height (default: 720)')
    parser.add_argument('--fps', type=int, default=30, help='Frames per second (default: 30)')
    parser.add_argument('--green-screen', action='store_true', help='Use green screen background for chroma keying')
    
    args = parser.parse_args()
    
    create_lyrics_video_with_audio(
        args.lrc_file,
        args.audio_file,
        args.output_file,
        width=args.width,
        height=args.height,
        fps=args.fps,
        green_screen=args.green_screen
    )

if __name__ == "__main__":
    # Example usage if no arguments provided
    if len(sys.argv) == 1:
        print("Usage examples:")
        print("  python lyrics_with_audio.py lyrics.lrc audio.mp3 output.mp4")
        print("  python lyrics_with_audio.py lyrics.lrc audio.flac output.mp4 --green-screen")
        print("\nFor this file:")
        print("  python lyrics_with_audio.py /mnt/user-data/uploads/02_Sic_Transit_Gloria_____Glory_Fades.lrc audio.mp3 output.mp4")
    else:
        main()
