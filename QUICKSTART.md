# Quick Start Guide

Get up and running with Lyrics Video Generator in 5 minutes!

## 🚀 Installation (2 minutes)

### Linux (Fedora/Ubuntu)

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/lyrics-video-generator.git
cd lyrics-video-generator

# 2. Install dependencies
pip3 install -r requirements.txt

# 3. Install FFmpeg (if not already installed)
# Fedora:
sudo dnf install ffmpeg
# Ubuntu:
sudo apt install ffmpeg
```

## 🎬 First Video (3 minutes)

### Method 1: GUI (Easiest)

```bash
# Launch the GUI
python3 lyrics_video_pyqt6.py
```

Then:
1. **Click "Browse..."** next to LRC File → Select your `.lrc` file
2. **Click "Browse..."** next to Audio File → Select your `.mp3` or `.flac`
3. **Click "Browse..."** next to Output → Choose where to save
4. **Click "🎬 Generate Video"**
5. **Wait** 2-5 minutes (depends on song length)
6. **Done!** Your video is ready!

### Method 2: Command Line (Fastest)

```bash
python3 lyrics_audio_final.py song.lrc song.mp3 output.mp4
```

## 📝 What You Need

### LRC File Example
```
[00:12.50]First line of lyrics
[00:17.20]Second line of lyrics
[00:21.80]Third line of lyrics
```

**Don't have an LRC file?**
- Use our sample: `examples/sample.lrc`
- Create one: [LRC Maker](https://lrcmaker.com/)
- Download: Search "[song name] lrc" online

### Audio File
Any of these formats work:
- MP3 ✅
- FLAC ✅
- WAV ✅
- OGG ✅
- M4A ✅

## 🎨 Customize (Optional)

### GUI: Point and Click
- **Colors**: Click the colored boxes
- **Resolution**: Choose from dropdown
- **Speed**: Adjust how fast text highlights
- **Font**: Upload your own .ttf file

### Command Line: Add Options
```bash
python3 lyrics_audio_final.py song.lrc song.mp3 output.mp4 \
  --width 1920 \
  --height 1080 \
  --speed 1.25 \
  --green-screen
```

## 🎤 For Karaoke Machines

### Create MP3+G Files

**GUI:**
1. Select "MP3+G (Karaoke Machine)" from Export Format
2. Generate as normal
3. Get `song.cdg` + `song.mp3`

**Command Line:**
```bash
python3 cdg_generator.py song.lrc song.mp3 output_name
```

## 📹 Output Formats

| Format | Best For | File Size |
|--------|----------|-----------|
| MP4 720p | YouTube, web | ~50-100MB |
| MP4 1080p | High quality | ~100-200MB |
| MP4 4K | Professional | ~500MB-1GB |
| MP3+G | Karaoke machines | ~5-10MB |

## ⚡ Tips for Best Results

### For YouTube Videos
```bash
# Settings: 1080p, 30fps, MP4
--width 1920 --height 1080 --fps 30
```

### For TikTok/Instagram Stories
```bash
# Settings: Vertical, 30fps
--width 1080 --height 1920 --fps 30
```

### For Karaoke Machines
```bash
# Use MP3+G format
python3 cdg_generator.py song.lrc song.mp3 karaoke
```

## 🐛 Troubleshooting

### "Command not found"
```bash
# Make script executable
chmod +x lyrics_video_pyqt6.py
```

### "No module named..."
```bash
# Reinstall dependencies
pip3 install -r requirements.txt
```

### "ffmpeg not found"
```bash
# Install FFmpeg
sudo dnf install ffmpeg  # Fedora
sudo apt install ffmpeg  # Ubuntu
```

### Video is black/broken
- Check your LRC file timestamps
- Verify audio file isn't corrupted
- Try with example files first

## 📚 Next Steps

1. **Read the full README**: More features and options
2. **Check FAQ**: Common questions answered
3. **Join discussions**: Share your creations!
4. **Report issues**: Help us improve

## 🎯 Examples

### Simple YouTube Video
```bash
python3 lyrics_audio_final.py \
  mysong.lrc \
  mysong.mp3 \
  youtube_video.mp4
```

### High Quality with Custom Speed
```bash
python3 lyrics_audio_final.py \
  mysong.lrc \
  mysong.flac \
  hq_video.mp4 \
  --width 1920 \
  --height 1080 \
  --fps 60 \
  --speed 1.25
```

### Green Screen for Editing
```bash
python3 lyrics_audio_final.py \
  mysong.lrc \
  mysong.mp3 \
  greenscreen.mp4 \
  --green-screen
```

## ⏱️ Processing Time

Typical processing times:
- 3-minute song, 720p: ~2-3 minutes
- 3-minute song, 1080p: ~3-5 minutes
- 3-minute song, 4K: ~8-12 minutes
- MP3+G generation: ~10-30 seconds

## 💡 Pro Tips

1. **Test with examples first** - Use `examples/sample.lrc`
2. **Start with 720p** - Faster processing, great quality
3. **Use 30fps** - Smooth playback, faster rendering
4. **Close other apps** - Frees up CPU/RAM
5. **Check timestamps** - Wrong timing = out of sync

## 🆘 Need Help?

- **Documentation**: Check `docs/` folder
- **FAQ**: `docs/FAQ.md`
- **Issues**: [GitHub Issues](https://github.com/yourusername/lyrics-video-generator/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/lyrics-video-generator/discussions)

---

**Ready to create? Launch the app and start making awesome lyric videos!** 🎵🎬

```bash
python3 lyrics_video_pyqt6.py
```
