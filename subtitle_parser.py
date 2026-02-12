#!/usr/bin/env python3
"""
Subtitle Parser Module
Supports LRC, SRT, and TTML formats for lyrics video generation
"""
import re
import xml.etree.ElementTree as ET
from typing import List, Tuple


def parse_lrc(filepath: str) -> List[Tuple[float, str]]:
    """
    Parse LRC (Lyrics) file format
    
    Supports both line-level and word-level timestamps:
    - Line-level: [MM:SS.ss]Lyric text
    - Word-level: [MM:SS.ss]Word1 <MM:SS.ss>Word2 <MM:SS.ss>Word3
    - Alternative: [MM:SS.ss]Word1 [MM:SS.ss]Word2 (inline timestamps)
    
    For word-level timestamps, we extract only the text without timestamps.
    """
    lyrics_data = []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            
            # Skip metadata lines [ar:], [ti:], [al:], etc.
            if re.match(r'\[[a-z]+:', line, re.IGNORECASE):
                continue
            
            # Match initial timestamp pattern [MM:SS.ss] or [HH:MM:SS.ss]
            match = re.match(r'\[(\d+):(\d+(?:\.\d+)?)\](.*)', line)
            if match:
                minutes = int(match.group(1))
                seconds = float(match.group(2))
                text = match.group(3).strip()
                
                total_seconds = minutes * 60 + seconds
                
                # Remove word-level timestamps from text
                # Patterns to remove:
                # - <MM:SS.ss> (angle brackets)
                # - [MM:SS.ss] (square brackets)
                # - <HH:MM:SS.ss> (with hours)
                # - [HH:MM:SS.ss] (with hours)
                
                # First remove angle bracket timestamps
                text = re.sub(r'<\d+:\d+(?:\.\d+)?>', '', text)
                
                # Then remove inline square bracket timestamps (but not the first one)
                # This handles lines like: [00:12.50]Word1 [00:12.80]Word2
                text = re.sub(r'\[\d+:\d+(?:\.\d+)?]', '', text)
                
                # Also handle curly braces (less common but exists)
                text = re.sub(r'{\d+:\d+(?:\.\d+)?}', '', text)
                
                # Clean up extra whitespace
                text = ' '.join(text.split())
                
                if text:  # Only add if there's actual text
                    lyrics_data.append((total_seconds, text))
    
    return sorted(lyrics_data, key=lambda x: x[0])


def parse_srt(filepath: str) -> List[Tuple[float, str]]:
    """
    Parse SRT (SubRip) file format
    
    Format:
    1
    00:00:12,500 --> 00:00:17,200
    First line of text
    
    2
    00:00:17,200 --> 00:00:21,800
    Second line of text
    """
    lyrics_data = []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split into subtitle blocks (separated by double newlines)
    blocks = re.split(r'\n\s*\n', content)
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) < 3:
            continue
        
        # Line 0: Index (e.g., "1")
        # Line 1: Timestamp (e.g., "00:00:12,500 --> 00:00:17,200")
        # Line 2+: Text content
        
        timestamp_line = lines[1]
        text_lines = lines[2:]
        
        # Parse timestamp
        match = re.match(r'(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)', timestamp_line)
        if match:
            # Start time
            start_hours = int(match.group(1))
            start_minutes = int(match.group(2))
            start_seconds = int(match.group(3))
            start_milliseconds = int(match.group(4))
            
            start_time = (start_hours * 3600 + 
                         start_minutes * 60 + 
                         start_seconds + 
                         start_milliseconds / 1000.0)
            
            # Combine text lines
            text = ' '.join(text_lines).strip()
            
            if text:
                lyrics_data.append((start_time, text))
    
    return sorted(lyrics_data, key=lambda x: x[0])


def parse_ttml(filepath: str) -> List[Tuple[float, str]]:
    """
    Parse TTML (Timed Text Markup Language) file format
    
    Format (simplified):
    <tt xmlns="http://www.w3.org/ns/ttml">
      <body>
        <div>
          <p begin="00:00:12.500" end="00:00:17.200">First line</p>
          <p begin="00:00:17.200" end="00:00:21.800">Second line</p>
        </div>
      </body>
    </tt>
    """
    lyrics_data = []
    
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()
        
        # Define namespaces
        namespaces = {
            'ttml': 'http://www.w3.org/ns/ttml',
            'tt': 'http://www.w3.org/ns/ttml'
        }
        
        # Try with namespace
        paragraphs = root.findall('.//ttml:p', namespaces)
        
        # If no results, try without namespace (some files don't use it properly)
        if not paragraphs:
            paragraphs = root.findall('.//p')
        
        for p in paragraphs:
            # Get begin time
            begin = p.get('begin')
            if not begin:
                continue
            
            # Parse time
            start_time = parse_ttml_time(begin)
            if start_time is None:
                continue
            
            # Get text (handle nested elements)
            text = get_text_content(p)
            
            if text:
                lyrics_data.append((start_time, text))
    
    except Exception as e:
        print(f"Error parsing TTML: {e}")
        return []
    
    return sorted(lyrics_data, key=lambda x: x[0])


def parse_ttml_time(time_str: str) -> float:
    """
    Parse TTML time format to seconds
    
    Supports:
    - HH:MM:SS.mmm (e.g., "00:00:12.500")
    - HH:MM:SS:frames (e.g., "00:00:12:15")
    - Seconds (e.g., "12.5s")
    """
    if not time_str:
        return None
    
    # Format: HH:MM:SS.mmm or HH:MM:SS,mmm
    match = re.match(r'(\d+):(\d+):(\d+)[.,](\d+)', time_str)
    if match:
        hours = int(match.group(1))
        minutes = int(match.group(2))
        seconds = int(match.group(3))
        fraction = int(match.group(4))
        
        # Determine if fraction is milliseconds or frames
        fraction_str = match.group(4)
        if len(fraction_str) == 3:
            milliseconds = fraction
        else:
            # Treat as frames at 30fps
            milliseconds = (fraction / 30.0) * 1000
        
        return hours * 3600 + minutes * 60 + seconds + milliseconds / 1000.0
    
    # Format: HH:MM:SS (no fraction)
    match = re.match(r'(\d+):(\d+):(\d+)$', time_str)
    if match:
        hours = int(match.group(1))
        minutes = int(match.group(2))
        seconds = int(match.group(3))
        return hours * 3600 + minutes * 60 + seconds
    
    # Format: seconds with 's' suffix (e.g., "12.5s")
    match = re.match(r'(\d+\.?\d*)s', time_str)
    if match:
        return float(match.group(1))
    
    # Format: milliseconds with 'ms' suffix
    match = re.match(r'(\d+)ms', time_str)
    if match:
        return float(match.group(1)) / 1000.0
    
    return None


def get_text_content(element) -> str:
    """
    Extract all text content from an XML element, including nested elements
    """
    text_parts = []
    
    # Get direct text
    if element.text:
        text_parts.append(element.text)
    
    # Get text from child elements
    for child in element:
        child_text = get_text_content(child)
        if child_text:
            text_parts.append(child_text)
        
        # Get tail text (text after child element)
        if child.tail:
            text_parts.append(child.tail)
    
    return ' '.join(text_parts).strip()


def detect_format(filepath: str) -> str:
    """
    Detect subtitle format based on file extension and content
    
    Returns: 'lrc', 'srt', 'ttml', or 'unknown'
    """
    filepath_lower = filepath.lower()
    
    # Check extension first
    if filepath_lower.endswith('.lrc'):
        return 'lrc'
    elif filepath_lower.endswith('.srt'):
        return 'srt'
    elif filepath_lower.endswith(('.ttml', '.xml', '.dfxp')):
        return 'ttml'
    
    # Try to detect from content
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            first_lines = ''.join([f.readline() for _ in range(10)])
        
        # Check for LRC format [MM:SS.ss]
        if re.search(r'\[\d+:\d+\.\d+\]', first_lines):
            return 'lrc'
        
        # Check for SRT format (number followed by timestamp with -->)
        if re.search(r'\d+\s*\n\d+:\d+:\d+[,.]?\d*\s*-->', first_lines):
            return 'srt'
        
        # Check for TTML/XML format
        if re.search(r'<(?:tt|ttml)', first_lines, re.IGNORECASE):
            return 'ttml'
    
    except:
        pass
    
    return 'unknown'


def parse_subtitle_file(filepath: str) -> List[Tuple[float, str]]:
    """
    Auto-detect format and parse subtitle file
    
    Returns list of (timestamp_seconds, text) tuples
    """
    format_type = detect_format(filepath)
    
    if format_type == 'lrc':
        return parse_lrc(filepath)
    elif format_type == 'srt':
        return parse_srt(filepath)
    elif format_type == 'ttml':
        return parse_ttml(filepath)
    else:
        # Try all parsers
        for parser in [parse_lrc, parse_srt, parse_ttml]:
            try:
                result = parser(filepath)
                if result:
                    return result
            except:
                continue
        
        raise ValueError(f"Unable to parse subtitle file: {filepath}")


def convert_format(input_file: str, output_file: str, output_format: str):
    """
    Convert between subtitle formats
    
    Args:
        input_file: Path to input subtitle file
        output_file: Path to output file
        output_format: 'lrc', 'srt', or 'ttml'
    """
    # Parse input
    lyrics_data = parse_subtitle_file(input_file)
    
    if not lyrics_data:
        raise ValueError("No lyrics data found in input file")
    
    # Write output
    if output_format == 'lrc':
        write_lrc(lyrics_data, output_file)
    elif output_format == 'srt':
        write_srt(lyrics_data, output_file)
    elif output_format == 'ttml':
        write_ttml(lyrics_data, output_file)
    else:
        raise ValueError(f"Unsupported output format: {output_format}")


def write_lrc(lyrics_data: List[Tuple[float, str]], output_file: str):
    """Write lyrics data to LRC format"""
    with open(output_file, 'w', encoding='utf-8') as f:
        for timestamp, text in lyrics_data:
            minutes = int(timestamp // 60)
            seconds = timestamp % 60
            f.write(f"[{minutes:02d}:{seconds:05.2f}]{text}\n")


def write_srt(lyrics_data: List[Tuple[float, str]], output_file: str):
    """Write lyrics data to SRT format"""
    with open(output_file, 'w', encoding='utf-8') as f:
        for idx, (start_time, text) in enumerate(lyrics_data, 1):
            # Calculate end time (start of next line or +3 seconds)
            if idx < len(lyrics_data):
                end_time = lyrics_data[idx][0]
            else:
                end_time = start_time + 3.0
            
            # Format timestamps
            start_str = format_srt_time(start_time)
            end_str = format_srt_time(end_time)
            
            f.write(f"{idx}\n")
            f.write(f"{start_str} --> {end_str}\n")
            f.write(f"{text}\n\n")


def write_ttml(lyrics_data: List[Tuple[float, str]], output_file: str):
    """Write lyrics data to TTML format"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write('<tt xmlns="http://www.w3.org/ns/ttml">\n')
        f.write('  <body>\n')
        f.write('    <div>\n')
        
        for idx, (start_time, text) in enumerate(lyrics_data):
            # Calculate end time
            if idx < len(lyrics_data) - 1:
                end_time = lyrics_data[idx + 1][0]
            else:
                end_time = start_time + 3.0
            
            start_str = format_ttml_time(start_time)
            end_str = format_ttml_time(end_time)
            
            # Escape XML special characters
            text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            
            f.write(f'      <p begin="{start_str}" end="{end_str}">{text}</p>\n')
        
        f.write('    </div>\n')
        f.write('  </body>\n')
        f.write('</tt>\n')


def format_srt_time(seconds: float) -> str:
    """Format seconds to SRT time format (HH:MM:SS,mmm)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def format_ttml_time(seconds: float) -> str:
    """Format seconds to TTML time format (HH:MM:SS.mmm)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{milliseconds:03d}"


def main():
    """Command-line interface for subtitle conversion"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Parse and convert subtitle formats (LRC, SRT, TTML)')
    parser.add_argument('input', help='Input subtitle file')
    parser.add_argument('--format', choices=['lrc', 'srt', 'ttml'], help='Output format')
    parser.add_argument('--output', help='Output file (optional)')
    parser.add_argument('--info', action='store_true', help='Show file info only')
    
    args = parser.parse_args()
    
    if args.info:
        # Show file information
        format_type = detect_format(args.input)
        print(f"File: {args.input}")
        print(f"Detected format: {format_type}")
        
        lyrics_data = parse_subtitle_file(args.input)
        print(f"Total lines: {len(lyrics_data)}")
        
        if lyrics_data:
            print(f"First timestamp: {lyrics_data[0][0]:.2f}s")
            print(f"Last timestamp: {lyrics_data[-1][0]:.2f}s")
            print(f"Duration: {lyrics_data[-1][0] - lyrics_data[0][0]:.2f}s")
            print("\nFirst 3 lines:")
            for timestamp, text in lyrics_data[:3]:
                print(f"  [{timestamp:6.2f}s] {text}")
    
    elif args.format:
        # Convert format
        output_file = args.output or args.input.rsplit('.', 1)[0] + f'.{args.format}'
        convert_format(args.input, output_file, args.format)
        print(f"Converted to {output_file}")
    
    else:
        # Just parse and show
        lyrics_data = parse_subtitle_file(args.input)
        print(f"Parsed {len(lyrics_data)} lines")
        for timestamp, text in lyrics_data:
            print(f"[{timestamp:6.2f}s] {text}")


if __name__ == '__main__':
    main()
