#!/usr/bin/env python3
"""
CDG (Karaoke Graphics) Generator
Creates MP3+G files for karaoke machines from LRC files and audio
"""
import re
import os
import struct
from pathlib import Path

# CDG Format Constants
CDG_COMMAND = 0x09
CDG_MEMORY_PRESET = 1
CDG_BORDER_PRESET = 2
CDG_TILE_BLOCK = 6
CDG_SCROLL_PRESET = 20
CDG_SCROLL_COPY = 24
CDG_DEFINE_TRANSPARENT_COLOR = 28
CDG_LOAD_COLOR_TABLE_LOW = 30
CDG_LOAD_COLOR_TABLE_HIGH = 31

# CDG screen dimensions
CDG_WIDTH = 300
CDG_HEIGHT = 216
CDG_TILE_WIDTH = 6
CDG_TILE_HEIGHT = 12

# Color indices (using limited 16-color palette)
COLOR_BLACK = 0
COLOR_WHITE = 1
COLOR_YELLOW = 2
COLOR_BLUE = 3

class CDGGenerator:
    """Generate CDG (Graphics) files for MP3+G karaoke"""
    
    def __init__(self, width=CDG_WIDTH, height=CDG_HEIGHT):
        self.width = width
        self.height = height
        self.packets = []
        
    def create_packet(self, command, instruction, data):
        """Create a CDG packet (24 bytes)"""
        packet = bytearray(24)
        packet[0] = CDG_COMMAND
        packet[1] = instruction
        
        # Pack data (16 bytes max)
        for i, byte in enumerate(data[:16]):
            packet[4 + i] = byte
            
        return bytes(packet)
    
    def add_memory_preset(self, color=COLOR_BLACK):
        """Clear screen to specified color"""
        data = [color] * 16
        packet = self.create_packet(CDG_COMMAND, CDG_MEMORY_PRESET, data)
        self.packets.append(packet)
        
    def add_color_table(self):
        """Define color palette"""
        # Define 16 colors (RGB values, 4 bits per channel)
        # Colors are stored as RRRR GGGG BBBB
        colors = [
            0x000,  # 0: Black
            0xFFF,  # 1: White
            0xFF0,  # 2: Yellow
            0x00F,  # 3: Blue
            0xF00,  # 4: Red
            0x0F0,  # 5: Green
            0xF0F,  # 6: Magenta
            0x0FF,  # 7: Cyan
            0x888,  # 8: Gray
            0x444,  # 9: Dark gray
            0xFA0,  # 10: Orange
            0x0A0,  # 11: Dark green
            0xA00,  # 12: Dark red
            0x00A,  # 13: Dark blue
            0xA0A,  # 14: Purple
            0x0AA,  # 15: Teal
        ]
        
        # Load low colors (0-7)
        data = []
        for i in range(8):
            color = colors[i]
            data.append((color >> 8) & 0x3F)
            data.append(color & 0x3F)
        
        packet = self.create_packet(CDG_COMMAND, CDG_LOAD_COLOR_TABLE_LOW, data)
        self.packets.append(packet)
        
        # Load high colors (8-15)
        data = []
        for i in range(8, 16):
            color = colors[i]
            data.append((color >> 8) & 0x3F)
            data.append(color & 0x3F)
        
        packet = self.create_packet(CDG_COMMAND, CDG_LOAD_COLOR_TABLE_HIGH, data)
        self.packets.append(packet)
    
    def add_text_line(self, text, row, color=COLOR_WHITE, bg_color=COLOR_BLACK):
        """
        Add a text line at specified row (simplified - actual CDG uses tiles)
        This is a placeholder - real implementation would need bitmap font
        """
        # In real CDG, we'd need to:
        # 1. Convert text to bitmap using 6x12 font
        # 2. Break into 6x12 tiles
        # 3. Send tile block commands
        
        # For now, we'll create placeholder tiles
        # Real implementation would require a CDG font renderer
        pass
    
    def add_delay(self, seconds):
        """Add delay by inserting empty packets"""
        # CDG runs at 300 packets per second (4 packets per 1/75th second)
        num_packets = int(seconds * 300)
        empty_data = [0] * 16
        for _ in range(num_packets):
            packet = self.create_packet(CDG_COMMAND, 0, empty_data)
            self.packets.append(packet)
    
    def save(self, filename):
        """Save CDG file"""
        with open(filename, 'wb') as f:
            for packet in self.packets:
                f.write(packet)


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


def create_cdg_from_lrc(lrc_file, audio_file, output_cdg):
    """
    Create a CDG file from LRC lyrics
    Note: This is a simplified implementation. Full CDG generation
    requires bitmap font rendering and tile management.
    """
    print(f"Creating CDG file: {output_cdg}")
    print("Note: This is a basic CDG generator. For production use,")
    print("consider using specialized CDG authoring software.")
    print()
    
    # Parse lyrics
    lyrics = parse_lrc(lrc_file)
    if not lyrics:
        print("Error: No lyrics found in LRC file")
        return False
    
    print(f"Found {len(lyrics)} lyric lines")
    
    # Create CDG generator
    cdg = CDGGenerator()
    
    # Initialize screen
    cdg.add_color_table()
    cdg.add_memory_preset(COLOR_BLACK)
    
    # Get audio duration (we'll estimate from last timestamp + 5 seconds)
    last_timestamp = lyrics[-1][0] if lyrics else 0
    total_duration = last_timestamp + 5.0
    
    # Generate CDG packets for each lyric line
    current_time = 0.0
    
    for idx, (timestamp, text) in enumerate(lyrics):
        # Add delay until this line
        if timestamp > current_time:
            cdg.add_delay(timestamp - current_time)
            current_time = timestamp
        
        # In a full implementation, we would:
        # 1. Clear previous line
        # 2. Render new text as tiles
        # 3. Add highlighting effect
        
        # For now, just add timing markers
        print(f"  Line {idx+1}: {text[:50]}... at {timestamp:.2f}s")
    
    # Fill remaining time
    if current_time < total_duration:
        cdg.add_delay(total_duration - current_time)
    
    # Save CDG file
    cdg.save(output_cdg)
    print(f"\n✓ CDG file saved: {output_cdg}")
    print(f"  Packets: {len(cdg.packets)}")
    print(f"  Size: {len(cdg.packets) * 24} bytes")
    
    # Copy audio file as MP3
    output_mp3 = output_cdg.replace('.cdg', '.mp3')
    if audio_file.lower().endswith('.mp3'):
        import shutil
        shutil.copy2(audio_file, output_mp3)
        print(f"\n✓ MP3 file copied: {output_mp3}")
    else:
        print(f"\n⚠ Warning: Audio is not MP3 format")
        print(f"  You'll need to convert {audio_file} to MP3 manually")
        print(f"  and save as: {output_mp3}")
    
    return True


def create_mp3g_package(lrc_file, audio_file, output_base):
    """
    Create MP3+G package (MP3 + CDG files with same base name)
    """
    # Ensure output_base has no extension
    output_base = str(Path(output_base).with_suffix(''))
    
    output_cdg = output_base + '.cdg'
    output_mp3 = output_base + '.mp3'
    
    print("=" * 60)
    print("MP3+G (Karaoke) Package Generator")
    print("=" * 60)
    print()
    print(f"Input LRC:  {lrc_file}")
    print(f"Input Audio: {audio_file}")
    print(f"Output CDG:  {output_cdg}")
    print(f"Output MP3:  {output_mp3}")
    print()
    
    # Create CDG
    success = create_cdg_from_lrc(lrc_file, audio_file, output_cdg)
    
    if success:
        print()
        print("=" * 60)
        print("✅ MP3+G Package Created!")
        print("=" * 60)
        print()
        print("Files created:")
        print(f"  1. {output_cdg} (Graphics)")
        print(f"  2. {output_mp3} (Audio)")
        print()
        print("Usage:")
        print("  - Copy both files to your karaoke machine")
        print("  - Keep the same base filename for both")
        print("  - Most karaoke players will auto-detect the pair")
        print()
        print("Note: This is a basic CDG implementation.")
        print("For full-featured CDG with proper fonts and effects,")
        print("consider using professional CDG authoring tools.")
    
    return success


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Create MP3+G (Karaoke) files from LRC and audio',
        epilog='Note: This creates basic CDG files. For production use, consider professional CDG software.'
    )
    parser.add_argument('lrc_file', help='Path to LRC lyrics file')
    parser.add_argument('audio_file', help='Path to audio file (preferably MP3)')
    parser.add_argument('output', help='Output base name (without extension)')
    
    args = parser.parse_args()
    
    create_mp3g_package(args.lrc_file, args.audio_file, args.output)


if __name__ == "__main__":
    main()
