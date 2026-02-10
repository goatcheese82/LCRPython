Name:           python3-lyrics-video-generator
Version:        1.0.0
Release:        1%{?dist}
Summary:        GUI application for creating karaoke-style lyrics videos

License:        MIT
URL:            https://github.com/yourusername/lyrics-video-generator
Source0:        lyrics-video-generator-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-setuptools
BuildRequires:  desktop-file-utils

Requires:       python3-PyQt6
Requires:       python3-moviepy
Requires:       python3-pillow
Requires:       python3-numpy
Requires:       ffmpeg

%description
Lyrics Video Generator is a PyQt6-based GUI application that creates
synchronized karaoke-style videos from LRC (lyrics) files and audio files.
Features include customizable colors, fonts, resolutions, and green screen
support for chroma keying.

%prep
%autosetup -n lyrics-video-generator-%{version}

%build
%py3_build

%install
%py3_install

# Install desktop file
mkdir -p %{buildroot}%{_datadir}/applications
desktop-file-install \
    --dir=%{buildroot}%{_datadir}/applications \
    lyrics-video-generator.desktop

# Install icon (if you have one)
# mkdir -p %{buildroot}%{_datadir}/pixmaps
# install -m 644 lyrics-video-generator.png %{buildroot}%{_datadir}/pixmaps/

%files
%doc README.md
%license LICENSE
%{python3_sitelib}/lyrics_video_pyqt6.py
%{python3_sitelib}/__pycache__/lyrics_video_pyqt6.*
%{python3_sitelib}/lyrics_video_generator-%{version}-py%{python3_version}.egg-info
%{_bindir}/lyrics-video-generator
%{_bindir}/lyrics-video-generator-gui
%{_datadir}/applications/lyrics-video-generator.desktop

%changelog
* Mon Feb 09 2026 Your Name <your.email@example.com> - 1.0.0-1
- Initial RPM release
- PyQt6 GUI application
- Support for LRC lyrics files
- Multiple resolution options
- Customizable colors and fonts
- Green screen support for chroma keying
- Background video processing with progress updates
