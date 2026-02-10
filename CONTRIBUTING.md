# Contributing to Lyrics Video Generator

First off, thank you for considering contributing to Lyrics Video Generator! It's people like you that make this tool better for everyone.

## 🎯 Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to your.email@example.com.

## 🤔 How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the issue list as you might find out that you don't need to create one. When you are creating a bug report, please include as many details as possible:

**Bug Report Template:**
```markdown
**Describe the bug**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected behavior**
A clear and concise description of what you expected to happen.

**Screenshots**
If applicable, add screenshots to help explain your problem.

**Environment:**
 - OS: [e.g. Fedora 40]
 - Python Version: [e.g. 3.12]
 - Version: [e.g. 1.0.0]

**Additional context**
Add any other context about the problem here.
```

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, please include:

- **Use a clear and descriptive title**
- **Provide a step-by-step description** of the suggested enhancement
- **Provide specific examples** to demonstrate the steps
- **Describe the current behavior** and explain what you'd like to see instead
- **Explain why this enhancement would be useful**

### Pull Requests

1. **Fork the repo** and create your branch from `main`
2. **Make your changes** with clear, descriptive commits
3. **Add tests** if you've added code that should be tested
4. **Update documentation** if you've changed APIs or functionality
5. **Ensure tests pass** before submitting
6. **Submit your pull request**!

## 🏗️ Development Process

### Setting Up Development Environment

```bash
# Clone your fork
git clone https://github.com/yourusername/lyrics-video-generator.git
cd lyrics-video-generator

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Dev dependencies

# Run in development mode
python3 lyrics_video_pyqt6.py
```

### Development Dependencies

Create `requirements-dev.txt` with:
```
pytest>=7.0.0
pytest-cov>=4.0.0
black>=23.0.0
flake8>=6.0.0
mypy>=1.0.0
```

### Code Style

We use:
- **PEP 8** for Python code style
- **Black** for code formatting
- **Type hints** where appropriate

```bash
# Format code
black lyrics_video_pyqt6.py

# Check style
flake8 lyrics_video_pyqt6.py

# Type checking
mypy lyrics_video_pyqt6.py
```

### Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=. tests/

# Run specific test
pytest tests/test_lrc_parser.py
```

### Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
feat: add batch processing feature
fix: resolve text wrapping bug
docs: update installation instructions
style: format code with black
refactor: restructure video generation code
test: add tests for LRC parser
chore: update dependencies
```

## 📝 Coding Guidelines

### Python Style

```python
# Good
def parse_lrc(filepath: str) -> list[tuple[float, str]]:
    """Parse LRC file and return lyrics data.
    
    Args:
        filepath: Path to LRC file
        
    Returns:
        List of (timestamp, text) tuples
    """
    lyrics_data = []
    # ... implementation
    return lyrics_data

# Not preferred
def parse_lrc(filepath):
    lyrics_data = []
    # ... implementation
    return lyrics_data
```

### Documentation

- **Docstrings** for all functions and classes
- **Inline comments** for complex logic
- **README updates** for new features
- **Type hints** for function parameters and returns

### Error Handling

```python
# Good
try:
    audio = AudioFileClip(audio_file)
except FileNotFoundError:
    print(f"Error: Audio file not found: {audio_file}")
    return False
except Exception as e:
    print(f"Error loading audio: {e}")
    return False

# Not preferred
try:
    audio = AudioFileClip(audio_file)
except:
    pass
```

## 🔍 Code Review Process

### What We Look For

1. **Functionality** - Does it work as intended?
2. **Code Quality** - Is it readable and maintainable?
3. **Testing** - Are there adequate tests?
4. **Documentation** - Is it well documented?
5. **Performance** - Does it affect performance?
6. **Compatibility** - Does it work on all platforms?

### Review Timeline

- Small PRs (< 100 lines): 1-3 days
- Medium PRs (100-500 lines): 3-7 days
- Large PRs (> 500 lines): 1-2 weeks

## 🎨 Adding Features

### Feature Request Process

1. **Open an issue** describing the feature
2. **Discuss** with maintainers
3. **Get approval** before implementing
4. **Implement** following guidelines
5. **Submit PR** with tests and docs

### Feature Categories

**High Priority:**
- Bug fixes
- Performance improvements
- Security updates
- Critical features

**Medium Priority:**
- Quality of life improvements
- Documentation updates
- New export formats
- UI enhancements

**Low Priority:**
- Nice-to-have features
- Code refactoring
- Style updates

## 📦 Release Process

1. Update version in `setup.py`
2. Update `CHANGELOG.md`
3. Create git tag: `git tag v1.0.0`
4. Push tag: `git push origin v1.0.0`
5. GitHub Actions builds and publishes

## 🐛 Bug Triage

### Priority Levels

**P0 - Critical:**
- Application crashes
- Data loss
- Security vulnerabilities
- **Timeline**: Fix immediately

**P1 - High:**
- Major functionality broken
- Significant performance issues
- **Timeline**: Fix within 1 week

**P2 - Medium:**
- Minor functionality issues
- UI glitches
- **Timeline**: Fix within 1 month

**P3 - Low:**
- Cosmetic issues
- Nice-to-have improvements
- **Timeline**: Fix when possible

## 💬 Community

### Getting Help

- **GitHub Issues** - Bug reports and feature requests
- **GitHub Discussions** - Questions and general discussion
- **Email** - Direct communication with maintainers

### Maintainers

- @yourusername - Creator and maintainer

## 📋 Checklist

Before submitting a PR, ensure:

- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] New code has tests
- [ ] Documentation is updated
- [ ] Commit messages follow convention
- [ ] Branch is up to date with main
- [ ] PR description is clear and complete

## 🎓 Learning Resources

### Python & Qt
- [Python Documentation](https://docs.python.org/3/)
- [PyQt6 Documentation](https://www.riverbankcomputing.com/static/Docs/PyQt6/)
- [Qt Documentation](https://doc.qt.io/)

### Video Processing
- [MoviePy Documentation](https://zulko.github.io/moviepy/)
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)
- [Pillow Documentation](https://pillow.readthedocs.io/)

### Best Practices
- [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- [The Zen of Python](https://www.python.org/dev/peps/pep-0020/)

## 🏆 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation

## ❓ Questions?

Don't hesitate to ask! You can:
- Open a GitHub Discussion
- Comment on relevant issues
- Email the maintainers

---

Thank you for contributing to Lyrics Video Generator! 🎉

Your contributions make this project better for everyone. 🙏
