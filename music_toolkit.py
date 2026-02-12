#!/usr/bin/env python3
"""
Music Toolkit — Demucs Separator + Apple Music Downloader + Lyrics Aligner + Karaoke
A PyQt6 interface combining stem separation, Apple Music downloading,
word-level lyrics alignment, and one-click karaoke generation.
"""

import os
import sys
import subprocess
import re
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QFileDialog, QListWidget,
    QGroupBox, QLineEdit, QCheckBox, QProgressBar, QTextEdit,
    QSpinBox, QAbstractItemView, QTabWidget, QSizePolicy,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal


# ─── Stylesheet ───────────────────────────────────────────────────────────────

STYLESHEET = """
QMainWindow {
    background-color: #0e0e12;
}
QWidget {
    color: #d4d4d8;
    font-size: 13px;
}
QTabWidget::pane {
    border: 1px solid #27272a;
    border-radius: 6px;
    background-color: #0e0e12;
    top: -1px;
}
QTabBar::tab {
    background-color: #18181b;
    border: 1px solid #27272a;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 8px 24px;
    margin-right: 2px;
    font-weight: bold;
    color: #71717a;
}
QTabBar::tab:selected {
    background-color: #0e0e12;
    color: #f4f4f5;
    border-bottom: 2px solid #dc2626;
}
QTabBar::tab:hover:!selected {
    background-color: #27272a;
    color: #a1a1aa;
}
QGroupBox {
    background-color: #18181b;
    border: 1px solid #27272a;
    border-radius: 6px;
    margin-top: 16px;
    padding: 14px 10px 10px 10px;
    font-weight: bold;
    font-size: 12px;
    color: #a1a1aa;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    top: 2px;
    padding: 0 6px;
    color: #a1a1aa;
}
QPushButton {
    background-color: #27272a;
    border: 1px solid #3f3f46;
    border-radius: 5px;
    padding: 7px 18px;
    font-weight: 500;
    color: #e4e4e7;
}
QPushButton:hover {
    background-color: #3f3f46;
    border-color: #52525b;
}
QPushButton:pressed {
    background-color: #52525b;
}
QPushButton:disabled {
    background-color: #1c1c1f;
    color: #52525b;
    border-color: #27272a;
}
QPushButton#actionBtn {
    background-color: #dc2626;
    border: none;
    color: white;
    font-size: 14px;
    font-weight: bold;
    padding: 10px 32px;
    border-radius: 6px;
}
QPushButton#actionBtn:hover {
    background-color: #ef4444;
}
QPushButton#actionBtn:pressed {
    background-color: #b91c1c;
}
QPushButton#actionBtn:disabled {
    background-color: #451a1a;
    color: #7f1d1d;
}
QPushButton#stopBtn {
    background-color: #78350f;
    border: none;
    color: #fbbf24;
    font-weight: bold;
    padding: 10px 32px;
    border-radius: 6px;
}
QPushButton#stopBtn:hover {
    background-color: #92400e;
}
QListWidget {
    background-color: #0e0e12;
    border: 1px solid #27272a;
    border-radius: 4px;
    padding: 4px;
    font-size: 12px;
}
QListWidget::item {
    padding: 3px 4px;
    border-radius: 2px;
}
QListWidget::item:selected {
    background-color: #7f1d1d;
    color: white;
}
QComboBox {
    background-color: #27272a;
    border: 1px solid #3f3f46;
    border-radius: 4px;
    padding: 5px 10px;
    min-width: 120px;
}
QComboBox:hover {
    border-color: #52525b;
}
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #a1a1aa;
    margin-right: 8px;
}
QComboBox QAbstractItemView {
    background-color: #27272a;
    border: 1px solid #3f3f46;
    selection-background-color: #7f1d1d;
    outline: none;
}
QLineEdit {
    background-color: #0e0e12;
    border: 1px solid #27272a;
    border-radius: 4px;
    padding: 6px 10px;
}
QLineEdit:focus {
    border-color: #dc2626;
}
QSpinBox {
    background-color: #27272a;
    border: 1px solid #3f3f46;
    border-radius: 4px;
    padding: 4px 8px;
}
QCheckBox {
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #3f3f46;
    border-radius: 3px;
    background-color: #27272a;
}
QCheckBox::indicator:checked {
    background-color: #dc2626;
    border-color: #dc2626;
}
QProgressBar {
    background-color: #18181b;
    border: none;
    border-radius: 3px;
    height: 6px;
    text-align: center;
    font-size: 0px;
}
QProgressBar::chunk {
    background-color: #dc2626;
    border-radius: 3px;
}
QTextEdit {
    background-color: #0e0e12;
    border: 1px solid #27272a;
    border-radius: 4px;
    font-family: "JetBrains Mono", "Fira Code", "Cascadia Code", monospace;
    font-size: 11px;
    color: #71717a;
    padding: 6px;
}
QLabel#title {
    font-size: 22px;
    font-weight: bold;
    color: #f4f4f5;
}
QLabel#subtitle {
    font-size: 12px;
    color: #52525b;
}
QLabel#statusLabel {
    font-size: 12px;
    color: #a1a1aa;
    padding: 2px;
}
"""


# ─── Worker Threads ───────────────────────────────────────────────────────────

class DemucsWorker(QThread):
    progress = pyqtSignal(float)
    log_output = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, files, output_dir, model, stems, fmt, shifts, segment,
                 device, env_vars):
        super().__init__()
        self.files = files
        self.output_dir = output_dir
        self.model = model
        self.stems = stems
        self.fmt = fmt
        self.shifts = shifts
        self.segment = segment
        self.device = device
        self.env_vars = env_vars
        self._process = None
        self._cancelled = False

    def run(self):
        total = len(self.files)
        for i, filepath in enumerate(self.files):
            if self._cancelled:
                self.finished.emit(False, "Cancelled.")
                return

            self.log_output.emit(f"\n{'─'*60}")
            self.log_output.emit(f"  [{i+1}/{total}] {Path(filepath).name}")
            self.log_output.emit(f"{'─'*60}\n")

            cmd = self._build_command(filepath)
            self.log_output.emit(f"$ {' '.join(cmd)}\n")

            env = os.environ.copy()
            env.update(self.env_vars)

            try:
                self._process = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, bufsize=1, env=env,
                )
                for line in iter(self._process.stdout.readline, ''):
                    if self._cancelled:
                        self._process.terminate()
                        self.finished.emit(False, "Cancelled.")
                        return
                    self.log_output.emit(line.rstrip())
                    match = re.search(r'(\d+)%\|', line)
                    if match:
                        pct = float(match.group(1))
                        self.progress.emit(((i + pct / 100) / total) * 100)

                self._process.wait()
                if self._process.returncode != 0:
                    self.finished.emit(False, f"Demucs exited with code {self._process.returncode}")
                    return
                self.progress.emit(((i + 1) / total) * 100)
            except FileNotFoundError:
                self.finished.emit(False, "'demucs' not found. Is it installed in this environment?")
                return
            except Exception as e:
                self.finished.emit(False, str(e))
                return

        self.finished.emit(True, f"Done — {total} file(s) separated.")

    def _build_command(self, filepath):
        cmd = ["demucs", "-n", self.model]
        stem_map = {
            "Vocals / Accompaniment": "vocals",
            "Drums / No Drums": "drums",
            "Bass / No Bass": "bass",
            "Other / No Other": "other",
        }
        if self.stems in stem_map:
            cmd.extend(["--two-stems", stem_map[self.stems]])
        if self.fmt == "MP3":
            cmd.extend(["--mp3", "--mp3-bitrate", "320"])
        elif self.fmt in ("WAV float32", "FLAC (via float32 WAV)"):
            cmd.append("--float32")
        elif self.fmt == "WAV int24":
            cmd.append("--int24")
        if self.shifts > 0:
            cmd.extend(["--shifts", str(self.shifts)])
        if self.segment:
            cmd.extend(["--segment", str(self.segment)])
        if self.device == "CPU":
            cmd.extend(["-d", "cpu"])
        cmd.extend(["-o", self.output_dir])
        cmd.append(filepath)
        return cmd

    def cancel(self):
        self._cancelled = True
        if self._process and self._process.poll() is None:
            self._process.terminate()


class GamdlWorker(QThread):
    progress = pyqtSignal(float)
    log_output = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, urls, output_dir, cookies_path, lyrics_format,
                 save_lyrics, lyrics_only, save_cover, overwrite,
                 song_codec, cover_format, remux_mode):
        super().__init__()
        self.urls = urls
        self.output_dir = output_dir
        self.cookies_path = cookies_path
        self.lyrics_format = lyrics_format
        self.save_lyrics = save_lyrics
        self.lyrics_only = lyrics_only
        self.save_cover = save_cover
        self.overwrite = overwrite
        self.song_codec = song_codec
        self.cover_format = cover_format
        self.remux_mode = remux_mode
        self._process = None
        self._cancelled = False

    def run(self):
        total = len(self.urls)
        for i, url in enumerate(self.urls):
            if self._cancelled:
                self.finished.emit(False, "Cancelled.")
                return

            self.log_output.emit(f"\n{'─'*60}")
            self.log_output.emit(f"  [{i+1}/{total}] {url}")
            self.log_output.emit(f"{'─'*60}\n")

            cmd = self._build_command(url)
            self.log_output.emit(f"$ {' '.join(cmd)}\n")

            try:
                self._process = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, bufsize=1,
                )
                for line in iter(self._process.stdout.readline, ''):
                    if self._cancelled:
                        self._process.terminate()
                        self.finished.emit(False, "Cancelled.")
                        return
                    self.log_output.emit(line.rstrip())

                self._process.wait()
                if self._process.returncode != 0:
                    self.finished.emit(False, f"gamdl exited with code {self._process.returncode}")
                    return
                self.progress.emit(((i + 1) / total) * 100)
            except FileNotFoundError:
                self.finished.emit(False, "'gamdl' not found. Install with: pip install gamdl")
                return
            except Exception as e:
                self.finished.emit(False, str(e))
                return

        self.finished.emit(True, f"Done — {total} URL(s) downloaded.")

    def _build_command(self, url):
        cmd = ["gamdl"]

        if self.cookies_path:
            cmd.extend(["--cookies-path", self.cookies_path])

        if self.output_dir:
            cmd.extend(["--output-path", self.output_dir])

        if self.lyrics_only:
            cmd.append("--synced-lyrics-only")
        elif not self.save_lyrics:
            cmd.append("--no-synced-lyrics")

        if self.save_lyrics or self.lyrics_only:
            cmd.extend(["--synced-lyrics-format", self.lyrics_format])

        if self.save_cover:
            cmd.append("--save-cover")
            if self.cover_format != "jpg":
                cmd.extend(["--cover-format", self.cover_format])

        if self.overwrite:
            cmd.append("--overwrite")

        if self.song_codec != "aac":
            cmd.extend(["--song-codec", self.song_codec])

        if self.remux_mode != "ffmpeg":
            cmd.extend(["--remux-mode", self.remux_mode])

        cmd.append(url)
        return cmd

    def cancel(self):
        self._cancelled = True
        if self._process and self._process.poll() is None:
            self._process.terminate()


# ─── Demucs Tab ───────────────────────────────────────────────────────────────

class DemucsTab(QWidget):
    def __init__(self, log_box, progress_bar, status_label):
        super().__init__()
        self.log_box = log_box
        self.progress_bar = progress_bar
        self.status_label = status_label
        self.worker = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # ── Input Files ──
        file_group = QGroupBox("Input Files")
        file_layout = QVBoxLayout(file_group)

        btn_row = QHBoxLayout()
        self.add_btn = QPushButton("Add Files")
        self.add_btn.clicked.connect(self._add_files)
        btn_row.addWidget(self.add_btn)
        self.remove_btn = QPushButton("Remove Selected")
        self.remove_btn.clicked.connect(self._remove_selected)
        btn_row.addWidget(self.remove_btn)
        self.clear_btn = QPushButton("Clear All")
        self.clear_btn.clicked.connect(lambda: self.file_list.clear())
        btn_row.addWidget(self.clear_btn)
        btn_row.addStretch()
        file_layout.addLayout(btn_row)

        self.file_list = QListWidget()
        self.file_list.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection)
        self.file_list.setMinimumHeight(70)
        self.file_list.setMaximumHeight(120)
        file_layout.addWidget(self.file_list)
        layout.addWidget(file_group)

        # ── Options Row ──
        opts = QHBoxLayout()
        opts.setSpacing(10)

        stem_group = QGroupBox("Stems")
        sl = QVBoxLayout(stem_group)
        self.stem_combo = QComboBox()
        self.stem_combo.addItems([
            "All 4 stems",
            "Vocals / Accompaniment",
            "Drums / No Drums",
            "Bass / No Bass",
            "Other / No Other",
        ])
        sl.addWidget(self.stem_combo)
        opts.addWidget(stem_group)

        model_group = QGroupBox("Model")
        ml = QVBoxLayout(model_group)
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "htdemucs", "htdemucs_ft", "htdemucs_6s",
            "hdemucs_mmi", "mdx", "mdx_extra", "mdx_extra_q",
        ])
        self.model_combo.setToolTip(
            "htdemucs: default Hybrid Transformer\n"
            "htdemucs_ft: fine-tuned, 4x slower, better quality\n"
            "htdemucs_6s: 6 sources (adds guitar + piano)\n"
            "hdemucs_mmi: Hybrid Demucs v3\n"
            "mdx / mdx_extra: MDX challenge models\n"
            "mdx_extra_q: quantized, smaller download")
        ml.addWidget(self.model_combo)
        opts.addWidget(model_group)

        fmt_group = QGroupBox("Output Format")
        fl = QVBoxLayout(fmt_group)
        self.fmt_combo = QComboBox()
        self.fmt_combo.addItems([
            "WAV int16", "WAV int24", "WAV float32", "MP3",
            "FLAC (via float32 WAV)",
        ])
        self.fmt_combo.setCurrentIndex(2)
        fl.addWidget(self.fmt_combo)
        opts.addWidget(fmt_group)

        layout.addLayout(opts)

        # ── Advanced ──
        adv_group = QGroupBox("Advanced")
        adv = QHBoxLayout(adv_group)

        adv.addWidget(QLabel("Device:"))
        self.device_combo = QComboBox()
        self.device_combo.addItems(["GPU (auto)", "CPU"])
        adv.addWidget(self.device_combo)
        adv.addSpacing(16)

        adv.addWidget(QLabel("Shifts:"))
        self.shift_spin = QSpinBox()
        self.shift_spin.setRange(0, 10)
        self.shift_spin.setValue(0)
        adv.addWidget(self.shift_spin)
        adv.addSpacing(16)

        adv.addWidget(QLabel("Segment (s):"))
        self.seg_spin = QSpinBox()
        self.seg_spin.setRange(0, 120)
        self.seg_spin.setValue(0)
        self.seg_spin.setSpecialValueText("Default")
        adv.addWidget(self.seg_spin)
        adv.addStretch()

        layout.addWidget(adv_group)

        # ── Output Dir ──
        out_group = QGroupBox("Output Directory")
        out_l = QHBoxLayout(out_group)
        self.out_entry = QLineEdit(str(Path.home() / "separated"))
        out_l.addWidget(self.out_entry, stretch=1)
        browse = QPushButton("Browse")
        browse.clicked.connect(self._browse_output)
        out_l.addWidget(browse)
        layout.addWidget(out_group)

        # ── Environment ──
        env_group = QGroupBox("Environment")
        env_l = QHBoxLayout(env_group)
        self.hsa_check = QCheckBox("HSA_OVERRIDE_GFX_VERSION = 10.3.0")
        self.hsa_check.setChecked(True)
        self.hsa_check.setToolTip("Required for AMD RDNA2 GPUs (RX 6000 series)")
        env_l.addWidget(self.hsa_check)
        env_l.addStretch()
        layout.addWidget(env_group)

        # ── Action Row ──
        act = QHBoxLayout()
        act.addStretch()
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setObjectName("stopBtn")
        self.stop_btn.clicked.connect(self._stop)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setFixedWidth(100)
        act.addWidget(self.stop_btn)
        self.sep_btn = QPushButton("Separate")
        self.sep_btn.setObjectName("actionBtn")
        self.sep_btn.clicked.connect(self._start)
        self.sep_btn.setFixedWidth(160)
        act.addWidget(self.sep_btn)
        layout.addLayout(act)

    def _add_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Audio Files", "",
            "Audio (*.mp3 *.flac *.wav *.ogg *.m4a *.wma *.aac *.opus *.aiff);;All (*)")
        existing = {self.file_list.item(i).text()
                    for i in range(self.file_list.count())}
        for f in files:
            if f not in existing:
                self.file_list.addItem(f)

    def _remove_selected(self):
        for item in reversed(self.file_list.selectedItems()):
            self.file_list.takeItem(self.file_list.row(item))

    def _browse_output(self):
        d = QFileDialog.getExistingDirectory(self, "Output Directory",
                                             self.out_entry.text())
        if d:
            self.out_entry.setText(d)

    def _start(self):
        if self.file_list.count() == 0:
            self.status_label.setText("No files selected.")
            return

        files = [self.file_list.item(i).text()
                 for i in range(self.file_list.count())]
        env_vars = {}
        if self.hsa_check.isChecked():
            env_vars["HSA_OVERRIDE_GFX_VERSION"] = "10.3.0"

        self.log_box.clear()
        self.progress_bar.setValue(0)
        self.status_label.setText("Separating...")
        self._set_running(True)

        self.worker = DemucsWorker(
            files=files,
            output_dir=self.out_entry.text(),
            model=self.model_combo.currentText(),
            stems=self.stem_combo.currentText(),
            fmt=self.fmt_combo.currentText(),
            shifts=self.shift_spin.value(),
            segment=self.seg_spin.value() if self.seg_spin.value() > 0 else None,
            device="CPU" if self.device_combo.currentText() == "CPU" else "GPU",
            env_vars=env_vars,
        )
        self.worker.progress.connect(lambda v: self.progress_bar.setValue(int(v)))
        self.worker.log_output.connect(self._on_log)
        self.worker.finished.connect(self._on_finished)
        self.worker.start()

    def _stop(self):
        if self.worker:
            self.worker.cancel()
            self.status_label.setText("Stopping...")

    def _on_log(self, text):
        self.log_box.append(text)
        sb = self.log_box.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _on_finished(self, ok, msg):
        self._set_running(False)
        self.status_label.setText(msg)
        if ok:
            self.progress_bar.setValue(100)

    def _set_running(self, running):
        self.sep_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)
        self.add_btn.setEnabled(not running)


# ─── Gamdl Tab ────────────────────────────────────────────────────────────────

class GamdlTab(QWidget):
    def __init__(self, log_box, progress_bar, status_label):
        super().__init__()
        self.log_box = log_box
        self.progress_bar = progress_bar
        self.status_label = status_label
        self.worker = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # ── URLs ──
        url_group = QGroupBox("Apple Music URLs")
        url_layout = QVBoxLayout(url_group)

        url_input_row = QHBoxLayout()
        self.url_entry = QLineEdit()
        self.url_entry.setPlaceholderText(
            "Paste Apple Music URL (song, album, playlist, artist)...")
        self.url_entry.returnPressed.connect(self._add_url)
        url_input_row.addWidget(self.url_entry, stretch=1)
        add_btn = QPushButton("Add")
        add_btn.clicked.connect(self._add_url)
        url_input_row.addWidget(add_btn)
        url_layout.addLayout(url_input_row)

        self.url_list = QListWidget()
        self.url_list.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection)
        self.url_list.setMinimumHeight(60)
        self.url_list.setMaximumHeight(120)
        url_layout.addWidget(self.url_list)

        list_btns = QHBoxLayout()
        rm_btn = QPushButton("Remove Selected")
        rm_btn.clicked.connect(self._remove_selected)
        list_btns.addWidget(rm_btn)
        clr_btn = QPushButton("Clear All")
        clr_btn.clicked.connect(lambda: self.url_list.clear())
        list_btns.addWidget(clr_btn)
        list_btns.addStretch()
        url_layout.addLayout(list_btns)

        layout.addWidget(url_group)

        # ── Options Row 1: Quality ──
        opts1 = QHBoxLayout()
        opts1.setSpacing(10)

        # Song Codec
        codec_group = QGroupBox("Song Codec")
        codec_l = QVBoxLayout(codec_group)
        self.codec_combo = QComboBox()
        self.codec_combo.addItems([
            "aac", "aac-he", "aac-binaural", "aac-downmix", "alac",
        ])
        self.codec_combo.setToolTip(
            "aac: AAC 256kbps (default, works with cookies only)\n"
            "aac-he: AAC-HE 64kbps\n"
            "aac-binaural: Spatial Audio binaural AAC\n"
            "aac-downmix: Spatial Audio downmixed to stereo\n"
            "alac: Lossless up to 24-bit/192kHz (requires wrapper)")
        codec_l.addWidget(self.codec_combo)
        opts1.addWidget(codec_group)

        # Synced Lyrics
        lyrics_group = QGroupBox("Synced Lyrics")
        ll = QVBoxLayout(lyrics_group)
        self.lyrics_check = QCheckBox("Download synced lyrics")
        self.lyrics_check.setChecked(True)
        ll.addWidget(self.lyrics_check)
        fmt_row = QHBoxLayout()
        fmt_row.addWidget(QLabel("Format:"))
        self.lyrics_fmt = QComboBox()
        self.lyrics_fmt.addItems(["lrc", "srt", "ttml"])
        self.lyrics_fmt.setToolTip(
            "lrc: Standard synced lyrics (most compatible)\n"
            "srt: SubRip subtitle format (more precise timing)\n"
            "ttml: Native Apple Music format (least compatible)")
        fmt_row.addWidget(self.lyrics_fmt)
        fmt_row.addStretch()
        ll.addLayout(fmt_row)
        self.lyrics_only_check = QCheckBox("Lyrics only (no audio)")
        ll.addWidget(self.lyrics_only_check)
        opts1.addWidget(lyrics_group)

        # Cover & Remux
        extra_group = QGroupBox("Options")
        el = QVBoxLayout(extra_group)

        self.cover_check = QCheckBox("Save cover art as separate file")
        el.addWidget(self.cover_check)

        cover_row = QHBoxLayout()
        cover_row.addWidget(QLabel("Cover format:"))
        self.cover_fmt = QComboBox()
        self.cover_fmt.addItems(["jpg", "png", "raw"])
        self.cover_fmt.setToolTip(
            "jpg: JPEG (default, smaller)\n"
            "png: PNG (lossless)\n"
            "raw: Original format from Apple")
        cover_row.addWidget(self.cover_fmt)
        cover_row.addStretch()
        el.addLayout(cover_row)

        remux_row = QHBoxLayout()
        remux_row.addWidget(QLabel("Remux mode:"))
        self.remux_combo = QComboBox()
        self.remux_combo.addItems(["ffmpeg", "mp4box"])
        self.remux_combo.setToolTip(
            "ffmpeg: Default, no extra tools needed\n"
            "mp4box: Requires MP4Box installed")
        remux_row.addWidget(self.remux_combo)
        remux_row.addStretch()
        el.addLayout(remux_row)

        self.overwrite_check = QCheckBox("Overwrite existing files")
        el.addWidget(self.overwrite_check)

        opts1.addWidget(extra_group)

        layout.addLayout(opts1)

        # ── Cookies ──
        cookie_group = QGroupBox("Cookies File")
        cl = QHBoxLayout(cookie_group)
        self.cookie_entry = QLineEdit()
        default_cookie = str(Path.home() / ".gamdl" / "cookies.txt")
        if not Path(default_cookie).exists():
            default_cookie = "cookies.txt"
        self.cookie_entry.setText(default_cookie)
        self.cookie_entry.setPlaceholderText("Path to cookies.txt")
        cl.addWidget(self.cookie_entry, stretch=1)
        cookie_browse = QPushButton("Browse")
        cookie_browse.clicked.connect(self._browse_cookies)
        cl.addWidget(cookie_browse)
        layout.addWidget(cookie_group)

        # ── Output Dir ──
        out_group = QGroupBox("Output Directory")
        ol = QHBoxLayout(out_group)
        self.out_entry = QLineEdit(str(Path.home() / "Music" / "Apple Music"))
        ol.addWidget(self.out_entry, stretch=1)
        out_browse = QPushButton("Browse")
        out_browse.clicked.connect(self._browse_output)
        ol.addWidget(out_browse)
        layout.addWidget(out_group)

        # ── Action Row ──
        act = QHBoxLayout()
        act.addStretch()
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setObjectName("stopBtn")
        self.stop_btn.clicked.connect(self._stop)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setFixedWidth(100)
        act.addWidget(self.stop_btn)
        self.dl_btn = QPushButton("Download")
        self.dl_btn.setObjectName("actionBtn")
        self.dl_btn.clicked.connect(self._start)
        self.dl_btn.setFixedWidth(160)
        act.addWidget(self.dl_btn)
        layout.addLayout(act)

    def _add_url(self):
        url = self.url_entry.text().strip()
        if url and "apple.com" in url:
            existing = {self.url_list.item(i).text()
                        for i in range(self.url_list.count())}
            if url not in existing:
                self.url_list.addItem(url)
            self.url_entry.clear()
        elif url:
            self.status_label.setText("Please enter a valid Apple Music URL.")

    def _remove_selected(self):
        for item in reversed(self.url_list.selectedItems()):
            self.url_list.takeItem(self.url_list.row(item))

    def _browse_cookies(self):
        f, _ = QFileDialog.getOpenFileName(
            self, "Select Cookies File", "",
            "Text Files (*.txt);;All Files (*)")
        if f:
            self.cookie_entry.setText(f)

    def _browse_output(self):
        d = QFileDialog.getExistingDirectory(self, "Output Directory",
                                             self.out_entry.text())
        if d:
            self.out_entry.setText(d)

    def _start(self):
        if self.url_list.count() == 0:
            self.status_label.setText("No URLs added.")
            return

        urls = [self.url_list.item(i).text()
                for i in range(self.url_list.count())]

        self.log_box.clear()
        self.progress_bar.setValue(0)
        self.status_label.setText("Downloading...")
        self._set_running(True)

        self.worker = GamdlWorker(
            urls=urls,
            output_dir=self.out_entry.text(),
            cookies_path=self.cookie_entry.text(),
            lyrics_format=self.lyrics_fmt.currentText(),
            save_lyrics=self.lyrics_check.isChecked(),
            lyrics_only=self.lyrics_only_check.isChecked(),
            save_cover=self.cover_check.isChecked(),
            overwrite=self.overwrite_check.isChecked(),
            song_codec=self.codec_combo.currentText(),
            cover_format=self.cover_fmt.currentText(),
            remux_mode=self.remux_combo.currentText(),
        )
        self.worker.progress.connect(lambda v: self.progress_bar.setValue(int(v)))
        self.worker.log_output.connect(self._on_log)
        self.worker.finished.connect(self._on_finished)
        self.worker.start()

    def _stop(self):
        if self.worker:
            self.worker.cancel()
            self.status_label.setText("Stopping...")

    def _on_log(self, text):
        self.log_box.append(text)
        sb = self.log_box.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _on_finished(self, ok, msg):
        self._set_running(False)
        self.status_label.setText(msg)
        if ok:
            self.progress_bar.setValue(100)

    def _set_running(self, running):
        self.dl_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)


# ─── Alignment Worker ─────────────────────────────────────────────────────────

class AlignmentWorker(QThread):
    progress = pyqtSignal(float)
    log_output = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, audio_file, lyrics_file, output_dir, whisper_model,
                 language, output_formats, use_vocals, env_vars):
        super().__init__()
        self.audio_file = audio_file
        self.lyrics_file = lyrics_file
        self.output_dir = output_dir
        self.whisper_model = whisper_model
        self.language = language
        self.output_formats = output_formats  # list of "lrc", "srt", "ass"
        self.use_vocals = use_vocals
        self.env_vars = env_vars
        self._cancelled = False

    def run(self):
        try:
            env = os.environ.copy()
            env.update(self.env_vars)

            audio_path = self.audio_file
            stem_name = Path(self.audio_file).stem

            # ── Step 1: Separate vocals if requested ──
            if self.use_vocals:
                self.log_output.emit("═" * 60)
                self.log_output.emit("  Step 1: Separating vocals with Demucs...")
                self.log_output.emit("═" * 60 + "\n")
                self.progress.emit(5)

                sep_dir = str(Path(self.output_dir) / "_temp_vocals")
                cmd = ["demucs", "--two-stems=vocals", "-n", "htdemucs",
                       "--float32", "-o", sep_dir, self.audio_file]
                self.log_output.emit(f"$ {' '.join(cmd)}\n")

                proc = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, bufsize=1, env=env,
                )
                for line in iter(proc.stdout.readline, ''):
                    if self._cancelled:
                        proc.terminate()
                        self.finished.emit(False, "Cancelled.")
                        return
                    self.log_output.emit(line.rstrip())
                    match = re.search(r'(\d+)%\|', line)
                    if match:
                        self.progress.emit(5 + float(match.group(1)) * 0.35)

                proc.wait()
                if proc.returncode != 0:
                    self.finished.emit(False, "Demucs separation failed.")
                    return

                # Find the vocals file
                vocals_glob = list(Path(sep_dir).rglob("vocals.*"))
                if not vocals_glob:
                    self.finished.emit(False, "Could not find separated vocals file.")
                    return
                audio_path = str(vocals_glob[0])
                self.log_output.emit(f"\n  Using vocals: {audio_path}\n")
                self.progress.emit(40)
            else:
                self.progress.emit(10)

            # ── Step 2: Parse lyrics from LRC/SRT ──
            self.log_output.emit("\n" + "═" * 60)
            step = "2" if self.use_vocals else "1"
            self.log_output.emit(f"  Step {step}: Parsing lyrics...")
            self.log_output.emit("═" * 60 + "\n")

            lyrics_text = Path(self.lyrics_file).read_text(encoding="utf-8")
            lyrics_ext = Path(self.lyrics_file).suffix.lower()

            if lyrics_ext == ".lrc":
                segments = self._parse_lrc(lyrics_text)
            elif lyrics_ext == ".srt":
                segments = self._parse_srt(lyrics_text)
            else:
                # Try as plain text
                segments = [{"text": line.strip()} for line in lyrics_text.splitlines()
                            if line.strip()]

            if not segments:
                self.finished.emit(False, "Could not parse any lyrics from the file.")
                return

            plain_text = "\n".join(s["text"] for s in segments if s.get("text"))
            self.log_output.emit(f"  Found {len(segments)} lyric lines\n")
            self.progress.emit(45)

            # ── Step 3: Run stable-ts forced alignment ──
            self.log_output.emit("═" * 60)
            step = "3" if self.use_vocals else "2"
            self.log_output.emit(f"  Step {step}: Running forced alignment with stable-ts...")
            self.log_output.emit("═" * 60 + "\n")

            import stable_whisper
            self.log_output.emit(f"  Loading Whisper model '{self.whisper_model}'...")
            self.progress.emit(50)

            model = stable_whisper.load_model(self.whisper_model)
            self.log_output.emit("  Model loaded. Aligning...\n")
            self.progress.emit(55)

            result = model.align(audio_path, plain_text, language=self.language)
            self.log_output.emit("  Alignment complete!\n")
            self.progress.emit(80)

            # ── Step 4: Write output files ──
            self.log_output.emit("═" * 60)
            step = "4" if self.use_vocals else "3"
            self.log_output.emit(f"  Step {step}: Writing output files...")
            self.log_output.emit("═" * 60 + "\n")

            os.makedirs(self.output_dir, exist_ok=True)
            written = []

            if "lrc" in self.output_formats:
                lrc_path = str(Path(self.output_dir) / f"{stem_name}_word.lrc")
                self._write_word_lrc(result, lrc_path)
                written.append(lrc_path)
                self.log_output.emit(f"  ✓ {lrc_path}")

            if "srt" in self.output_formats:
                srt_path = str(Path(self.output_dir) / f"{stem_name}_word.srt")
                self._write_word_srt(result, srt_path)
                written.append(srt_path)
                self.log_output.emit(f"  ✓ {srt_path}")

            if "ass" in self.output_formats:
                ass_path = str(Path(self.output_dir) / f"{stem_name}_karaoke.ass")
                # Convert result segments to lines_data format
                lines_for_ass = []
                for seg in result.segments:
                    if seg.words:
                        lines_for_ass.append({
                            "text": "".join(w.word for w in seg.words).strip(),
                            "start": seg.start,
                            "end": seg.end,
                            "words": seg.words,
                        })
                self._write_karaoke_ass(lines_for_ass, ass_path)
                written.append(ass_path)
                self.log_output.emit(f"  ✓ {ass_path}")

            self.progress.emit(100)
            self.finished.emit(True,
                f"Done — {len(written)} file(s) written to {self.output_dir}")

        except ImportError:
            self.finished.emit(False,
                "stable-ts not installed. Run: pip install stable-ts")
        except Exception as e:
            self.finished.emit(False, f"Error: {e}")

    def cancel(self):
        self._cancelled = True

    @staticmethod
    def _parse_lrc(text):
        """Parse LRC format into segments with text."""
        segments = []
        for line in text.splitlines():
            match = re.match(r'\[(\d+):(\d+\.\d+)\]\s*(.*)', line)
            if match and match.group(3).strip():
                mins, secs = float(match.group(1)), float(match.group(2))
                segments.append({
                    "start": mins * 60 + secs,
                    "text": match.group(3).strip(),
                })
        return segments

    @staticmethod
    def _parse_srt(text):
        """Parse SRT format into segments with text."""
        segments = []
        blocks = re.split(r'\n\n+', text.strip())
        for block in blocks:
            lines = block.strip().splitlines()
            if len(lines) >= 3:
                time_match = re.match(
                    r'(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)',
                    lines[1])
                if time_match:
                    g = [float(x) for x in time_match.groups()]
                    start = g[0]*3600 + g[1]*60 + g[2] + g[3]/1000
                    txt = " ".join(lines[2:]).strip()
                    if txt:
                        segments.append({"start": start, "text": txt})
        return segments

    @staticmethod
    def _fmt_lrc_ts(seconds):
        """Format seconds as [mm:ss.xx]"""
        m = int(seconds // 60)
        s = seconds % 60
        return f"[{m:02d}:{s:05.2f}]"

    @staticmethod
    def _fmt_ass_ts(seconds):
        """Format seconds as h:mm:ss.cc for ASS"""
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = seconds % 60
        return f"{h}:{m:02d}:{s:05.2f}"

    @staticmethod
    def _write_word_lrc(result, path):
        """Write enhanced LRC with word-level timestamps."""
        lines = []
        for seg in result.segments:
            if not seg.words:
                continue
            line_start = seg.words[0].start
            word_tags = ""
            for w in seg.words:
                ts = f"<{AlignmentWorker._fmt_lrc_ts(w.start)[1:-1]}>"
                word_tags += f"{ts}{w.word}"
            lines.append(f"{AlignmentWorker._fmt_lrc_ts(line_start)} {word_tags.strip()}")
        Path(path).write_text("\n".join(lines), encoding="utf-8")

    @staticmethod
    def _write_word_srt(result, path):
        """Write SRT with one subtitle per word."""
        entries = []
        idx = 1
        for seg in result.segments:
            for w in seg.words:
                if not w.word.strip():
                    continue
                start = AlignmentWorker._fmt_srt_ts(w.start)
                end = AlignmentWorker._fmt_srt_ts(w.end)
                entries.append(f"{idx}\n{start} --> {end}\n{w.word.strip()}\n")
                idx += 1
        Path(path).write_text("\n".join(entries), encoding="utf-8")

    @staticmethod
    def _fmt_srt_ts(seconds):
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    @staticmethod
    def _write_karaoke_ass(lines_data, path, font_name="Arial", font_size=60,
                           res_x=1920, res_y=1080):
        r"""Write ASS karaoke with 2 visible lines: active + upcoming.

        Layout:
          - Active line: center of zone (~42%), full brightness, karaoke highlight
          - Next line: below active (~58%), dimmed
          - Previous line: not shown (fades out when done)

        Transitions:
          - When active line finishes, it fades out in place
          - Next line scrolls up from next_y to active_y (visible scroll)
          - New upcoming line fades in at next_y
          - First line appears 2s early with fade-in
        """
        if not lines_data:
            Path(path).write_text("", encoding="utf-8")
            return

        center_x = res_x // 2
        active_y = int(res_y * 0.40)
        next_y = int(res_y * 0.56)
        # Exit position mirrors the distance: active_y - (next_y - active_y)
        scroll_dist = next_y - active_y
        exit_y = active_y - scroll_dist
        transition_dur = 0.8  # base scroll duration
        min_transition = 0.25  # minimum scroll time
        fade_in_ms = 500

        header = (
            "[Script Info]\n"
            "Title: Karaoke Lyrics\n"
            "ScriptType: v4.00+\n"
            "WrapStyle: 0\n"
            f"PlayResX: {res_x}\n"
            f"PlayResY: {res_y}\n"
            "\n"
            "[V4+ Styles]\n"
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,"
            "OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,"
            "ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,"
            "Alignment,MarginL,MarginR,MarginV,Encoding\n"
            f"Style: Active,{font_name},{font_size},"
            "&H00FFFFFF,&H0000D4FF,"
            "&H00000000,&H80000000,-1,0,0,0,"
            "100,100,0,0,1,3,1,"
            "8,0,0,0,1\n"
            f"Style: Upcoming,{font_name},{int(font_size * 0.85)},"
            "&H50FFFFFF,&H50FFFFFF,"
            "&H00000000,&H60000000,0,0,0,0,"
            "100,100,0,0,1,2,0,"
            "8,0,0,0,1\n"
            "\n"
            "[Events]\n"
            "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
        )

        fmt = AlignmentWorker._fmt_ass_ts
        events = []
        n = len(lines_data)

        for i, line in enumerate(lines_data):
            line_start = line["start"]
            line_end = line["end"]
            words = line.get("words", [])
            plain = line["text"]

            # Build karaoke text
            if words:
                k_text = ""
                for w in words:
                    dur_cs = max(1, int((w.end - w.start) * 100))
                    k_text += f"{{\\kf{dur_cs}}}{w.word}"
                k_text = k_text.strip()
            else:
                dur_cs = max(1, int((line_end - line_start) * 100))
                k_text = f"{{\\kf{dur_cs}}}{plain}"

            # ── 1. Scroll into active position ──
            if i == 0:
                # First line: fade in at active_y, 2s early
                appear = max(0, line_start - 2.0)
                events.append(
                    f"Dialogue: 2,"
                    f"{fmt(appear)},{fmt(line_start)},"
                    f"Active,,0,0,0,,"
                    f"{{\\pos({center_x},{active_y})"
                    f"\\fad(800,0)\\an8}}{plain}")
            else:
                # Both outgoing and incoming scroll simultaneously
                prev_end = lines_data[i - 1]["end"]
                prev_plain = lines_data[i - 1]["text"]

                # Scroll duration: use transition_dur but clamp to available
                # time and enforce minimum
                available = line_start - prev_end
                t_dur = min(transition_dur, available)
                t_dur = max(t_dur, min_transition)
                scroll_end = prev_end + t_dur
                # Still can't overshoot singing start
                scroll_end = min(scroll_end, line_start)
                t_dur = scroll_end - prev_end
                fade_out_ms = int(t_dur * 1000)

                # Outgoing: scroll from active_y up to exit_y + fade out
                events.append(
                    f"Dialogue: 1,"
                    f"{fmt(prev_end)},{fmt(scroll_end)},"
                    f"Active,,0,0,0,,"
                    f"{{\\move({center_x},{active_y}"
                    f",{center_x},{exit_y})"
                    f"\\fad(0,{fade_out_ms})\\an8}}{prev_plain}")

                # Incoming: scroll from next_y up to active_y
                events.append(
                    f"Dialogue: 2,"
                    f"{fmt(prev_end)},{fmt(scroll_end)},"
                    f"Active,,0,0,0,,"
                    f"{{\\move({center_x},{next_y}"
                    f",{center_x},{active_y})\\an8}}{plain}")

                # Hold at active_y if there's a gap before singing
                if scroll_end < line_start - 0.02:
                    events.append(
                        f"Dialogue: 2,"
                        f"{fmt(scroll_end)},{fmt(line_start)},"
                        f"Active,,0,0,0,,"
                        f"{{\\pos({center_x},{active_y})\\an8}}{plain}")

            # ── 2. Active: stationary with karaoke highlighting ──
            events.append(
                f"Dialogue: 3,"
                f"{fmt(line_start)},{fmt(line_end)},"
                f"Active,,0,0,0,,"
                f"{{\\pos({center_x},{active_y})\\an8}}{k_text}")

            # ── 3. Exit scroll for last line ──
            if i == n - 1:
                last_dur = max(min_transition, transition_dur)
                fade_ms = int(last_dur * 1000)
                events.append(
                    f"Dialogue: 1,"
                    f"{fmt(line_end)},{fmt(line_end + last_dur)},"
                    f"Active,,0,0,0,,"
                    f"{{\\move({center_x},{active_y}"
                    f",{center_x},{exit_y})"
                    f"\\fad(0,{fade_ms})\\an8}}{plain}")

            # ── 4. Show upcoming line during this line's singing ──
            if i + 1 < n:
                next_line = lines_data[i + 1]
                next_plain = next_line["text"]
                preview_start = line_start + 0.4
                preview_end = line_end
                if preview_start < preview_end - 0.1:
                    events.append(
                        f"Dialogue: 0,"
                        f"{fmt(preview_start)},{fmt(preview_end)},"
                        f"Upcoming,,0,0,0,,"
                        f"{{\\pos({center_x},{next_y})"
                        f"\\fad({fade_in_ms},0)\\an8}}{next_plain}")

        Path(path).write_text(header + "\n".join(events), encoding="utf-8")

    @staticmethod
    def _write_word_lrc_from_lines(karaoke_lines, path):
        """Write enhanced LRC with word timestamps, preserving original lines."""
        fmt = AlignmentWorker._fmt_lrc_ts
        lines = []
        for kl in karaoke_lines:
            words = kl.get("words", [])
            if words:
                line_start = words[0].start
                word_tags = ""
                for w in words:
                    ts = f"<{fmt(w.start)[1:-1]}>"
                    word_tags += f"{ts}{w.word}"
                lines.append(f"{fmt(line_start)} {word_tags.strip()}")
            else:
                # No word data, use line timestamp
                lines.append(f"{fmt(kl['start'])} {kl['text']}")
        Path(path).write_text("\n".join(lines), encoding="utf-8")


# ─── Alignment Tab ────────────────────────────────────────────────────────────

class AlignmentTab(QWidget):
    def __init__(self, log_box, progress_bar, status_label):
        super().__init__()
        self.log_box = log_box
        self.progress_bar = progress_bar
        self.status_label = status_label
        self.worker = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # ── Input Files ──
        input_group = QGroupBox("Input Files")
        il = QVBoxLayout(input_group)

        audio_row = QHBoxLayout()
        audio_row.addWidget(QLabel("Audio:"))
        self.audio_entry = QLineEdit()
        self.audio_entry.setPlaceholderText("Song audio file (mp3, flac, wav, m4a...)")
        audio_row.addWidget(self.audio_entry, stretch=1)
        audio_browse = QPushButton("Browse")
        audio_browse.clicked.connect(self._browse_audio)
        audio_row.addWidget(audio_browse)
        il.addLayout(audio_row)

        lyrics_row = QHBoxLayout()
        lyrics_row.addWidget(QLabel("Lyrics:"))
        self.lyrics_entry = QLineEdit()
        self.lyrics_entry.setPlaceholderText("LRC or SRT lyrics file")
        lyrics_row.addWidget(self.lyrics_entry, stretch=1)
        lyrics_browse = QPushButton("Browse")
        lyrics_browse.clicked.connect(self._browse_lyrics)
        lyrics_row.addWidget(lyrics_browse)
        il.addLayout(lyrics_row)

        layout.addWidget(input_group)

        # ── Options ──
        opts = QHBoxLayout()
        opts.setSpacing(10)

        # Model & Language
        model_group = QGroupBox("Whisper Model")
        ml = QVBoxLayout(model_group)
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "tiny", "base", "small", "medium", "large-v3",
        ])
        self.model_combo.setCurrentIndex(2)
        self.model_combo.setToolTip(
            "tiny: fastest, least accurate\n"
            "base: fast, decent\n"
            "small: good balance (recommended)\n"
            "medium: better accuracy, slower\n"
            "large-v3: best accuracy, slowest, ~3GB VRAM")
        ml.addWidget(self.model_combo)

        lang_row = QHBoxLayout()
        lang_row.addWidget(QLabel("Language:"))
        self.lang_entry = QLineEdit("en")
        self.lang_entry.setFixedWidth(60)
        self.lang_entry.setToolTip("ISO language code (en, es, ja, etc.)")
        lang_row.addWidget(self.lang_entry)
        lang_row.addStretch()
        ml.addLayout(lang_row)
        opts.addWidget(model_group)

        # Output Formats
        fmt_group = QGroupBox("Output Formats")
        fl = QVBoxLayout(fmt_group)
        self.lrc_check = QCheckBox("Enhanced LRC (word timestamps)")
        self.lrc_check.setChecked(True)
        fl.addWidget(self.lrc_check)
        self.srt_check = QCheckBox("SRT (word-per-subtitle)")
        self.srt_check.setChecked(True)
        fl.addWidget(self.srt_check)
        self.ass_check = QCheckBox("ASS/SSA (karaoke highlighting)")
        self.ass_check.setChecked(True)
        fl.addWidget(self.ass_check)
        opts.addWidget(fmt_group)

        # Pipeline Options
        pipe_group = QGroupBox("Pipeline")
        pl = QVBoxLayout(pipe_group)
        self.vocals_check = QCheckBox("Separate vocals first (Demucs)")
        self.vocals_check.setChecked(True)
        self.vocals_check.setToolTip(
            "Extracts vocals before alignment for much better accuracy.\n"
            "Adds processing time but strongly recommended.")
        pl.addWidget(self.vocals_check)

        self.hsa_check = QCheckBox("HSA_OVERRIDE_GFX_VERSION = 10.3.0")
        self.hsa_check.setChecked(True)
        self.hsa_check.setToolTip("Required for AMD RDNA2 GPUs")
        pl.addWidget(self.hsa_check)
        opts.addWidget(pipe_group)

        layout.addLayout(opts)

        # ── Output Dir ──
        out_group = QGroupBox("Output Directory")
        ol = QHBoxLayout(out_group)
        self.out_entry = QLineEdit(str(Path.home() / "aligned_lyrics"))
        ol.addWidget(self.out_entry, stretch=1)
        out_browse = QPushButton("Browse")
        out_browse.clicked.connect(self._browse_output)
        ol.addWidget(out_browse)
        layout.addWidget(out_group)

        # ── Action Row ──
        act = QHBoxLayout()
        act.addStretch()
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setObjectName("stopBtn")
        self.stop_btn.clicked.connect(self._stop)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setFixedWidth(100)
        act.addWidget(self.stop_btn)
        self.align_btn = QPushButton("Align Lyrics")
        self.align_btn.setObjectName("actionBtn")
        self.align_btn.clicked.connect(self._start)
        self.align_btn.setFixedWidth(160)
        act.addWidget(self.align_btn)
        layout.addLayout(act)

    def _browse_audio(self):
        f, _ = QFileDialog.getOpenFileName(
            self, "Select Audio File", "",
            "Audio (*.mp3 *.flac *.wav *.m4a *.ogg *.aac *.opus *.wma);;All (*)")
        if f:
            self.audio_entry.setText(f)

    def _browse_lyrics(self):
        f, _ = QFileDialog.getOpenFileName(
            self, "Select Lyrics File", "",
            "Lyrics (*.lrc *.srt *.txt);;All (*)")
        if f:
            self.lyrics_entry.setText(f)

    def _browse_output(self):
        d = QFileDialog.getExistingDirectory(self, "Output Directory",
                                             self.out_entry.text())
        if d:
            self.out_entry.setText(d)

    def _start(self):
        if not self.audio_entry.text():
            self.status_label.setText("No audio file selected.")
            return
        if not self.lyrics_entry.text():
            self.status_label.setText("No lyrics file selected.")
            return

        formats = []
        if self.lrc_check.isChecked():
            formats.append("lrc")
        if self.srt_check.isChecked():
            formats.append("srt")
        if self.ass_check.isChecked():
            formats.append("ass")
        if not formats:
            self.status_label.setText("Select at least one output format.")
            return

        env_vars = {}
        if self.hsa_check.isChecked():
            env_vars["HSA_OVERRIDE_GFX_VERSION"] = "10.3.0"

        self.log_box.clear()
        self.progress_bar.setValue(0)
        self.status_label.setText("Aligning lyrics...")
        self._set_running(True)

        self.worker = AlignmentWorker(
            audio_file=self.audio_entry.text(),
            lyrics_file=self.lyrics_entry.text(),
            output_dir=self.out_entry.text(),
            whisper_model=self.model_combo.currentText(),
            language=self.lang_entry.text().strip() or "en",
            output_formats=formats,
            use_vocals=self.vocals_check.isChecked(),
            env_vars=env_vars,
        )
        self.worker.progress.connect(lambda v: self.progress_bar.setValue(int(v)))
        self.worker.log_output.connect(self._on_log)
        self.worker.finished.connect(self._on_finished)
        self.worker.start()

    def _stop(self):
        if self.worker:
            self.worker.cancel()
            self.status_label.setText("Stopping...")

    def _on_log(self, text):
        self.log_box.append(text)
        sb = self.log_box.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _on_finished(self, ok, msg):
        self._set_running(False)
        self.status_label.setText(msg)
        if ok:
            self.progress_bar.setValue(100)

    def _set_running(self, running):
        self.align_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)


# ─── Karaoke Pipeline Worker ──────────────────────────────────────────────────

class KaraokeWorker(QThread):
    progress = pyqtSignal(float)
    log_output = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, url, output_dir, cookies_path, whisper_model,
                 language, mp3_bitrate, resolution, font_name, env_vars):
        super().__init__()
        self.url = url
        self.output_dir = output_dir
        self.cookies_path = cookies_path
        self.whisper_model = whisper_model
        self.language = language
        self.mp3_bitrate = mp3_bitrate
        self.resolution = resolution
        self.font_name = font_name
        self.env_vars = env_vars
        self._process = None
        self._cancelled = False

    def _log(self, msg):
        self.log_output.emit(msg)

    def _step_header(self, n, total, title):
        self._log(f"\n{'═' * 60}")
        self._log(f"  Step {n}/{total}: {title}")
        self._log(f"{'═' * 60}\n")

    def _run_cmd(self, cmd, env=None, progress_base=0, progress_span=0):
        """Run a subprocess, stream output, optionally parse progress."""
        self._log(f"$ {' '.join(cmd)}\n")
        try:
            self._process = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1, env=env,
            )
            for line in iter(self._process.stdout.readline, ''):
                if self._cancelled:
                    self._process.terminate()
                    return False
                self._log(line.rstrip())
                if progress_span > 0:
                    match = re.search(r'(\d+)%\|', line)
                    if match:
                        pct = float(match.group(1))
                        self.progress.emit(progress_base + pct / 100 * progress_span)
            self._process.wait()
            return self._process.returncode == 0
        except FileNotFoundError as e:
            self._log(f"  ERROR: Command not found: {e}")
            return False

    def run(self):
        try:
            env = os.environ.copy()
            env.update(self.env_vars)

            work_dir = Path(self.output_dir) / "_karaoke_work"
            work_dir.mkdir(parents=True, exist_ok=True)
            dl_dir = work_dir / "download"
            sep_dir = work_dir / "separated"

            # ── Step 1: Download song + LRC via gamdl ──
            self._step_header(1, 5, "Downloading from Apple Music (gamdl)...")
            self.progress.emit(2)

            cmd = ["gamdl"]
            if self.cookies_path:
                cmd.extend(["--cookies-path", self.cookies_path])
            cmd.extend(["--output-path", str(dl_dir)])
            cmd.extend(["--synced-lyrics-format", "lrc"])
            cmd.append("--overwrite")
            cmd.append(self.url)

            if not self._run_cmd(cmd):
                if self._cancelled:
                    self.finished.emit(False, "Cancelled.")
                else:
                    self.finished.emit(False, "gamdl download failed.")
                return
            self.progress.emit(15)

            # Find the downloaded audio and LRC
            audio_file = None
            lrc_file = None
            for f in dl_dir.rglob("*"):
                if f.suffix.lower() in (".m4a", ".mp3", ".flac", ".wav", ".ogg"):
                    audio_file = f
                elif f.suffix.lower() == ".lrc":
                    lrc_file = f

            if not audio_file:
                self.finished.emit(False, "No audio file found after download.")
                return
            if not lrc_file:
                self.finished.emit(False,
                    "No LRC file found. Song may not have synced lyrics on Apple Music.")
                return

            song_name = audio_file.stem
            self._log(f"\n  Audio: {audio_file.name}")
            self._log(f"  Lyrics: {lrc_file.name}")

            # ── Step 2: Separate stems with Demucs ──
            self._step_header(2, 5, "Separating vocals & instrumental (Demucs)...")
            self.progress.emit(18)

            cmd = ["demucs", "--two-stems=vocals", "-n", "htdemucs",
                   "--float32", "-o", str(sep_dir), str(audio_file)]

            if not self._run_cmd(cmd, env=env, progress_base=18, progress_span=32):
                if self._cancelled:
                    self.finished.emit(False, "Cancelled.")
                else:
                    self.finished.emit(False, "Demucs separation failed.")
                return
            self.progress.emit(50)

            # Find separated files
            vocals_path = None
            no_vocals_path = None
            for f in sep_dir.rglob("vocals.*"):
                vocals_path = f
            for f in sep_dir.rglob("no_vocals.*"):
                no_vocals_path = f

            if not vocals_path or not no_vocals_path:
                self.finished.emit(False, "Could not find separated audio files.")
                return

            self._log(f"\n  Vocals: {vocals_path.name}")
            self._log(f"  Instrumental: {no_vocals_path.name}")

            # ── Step 3: Align lyrics to vocals (stable-ts) ──
            self._step_header(3, 5, "Aligning lyrics word-by-word (stable-ts)...")
            self.progress.emit(52)

            lyrics_text = lrc_file.read_text(encoding="utf-8")
            lrc_lines = AlignmentWorker._parse_lrc(lyrics_text)
            if not lrc_lines:
                self.finished.emit(False, "Could not parse any lyrics from LRC file.")
                return

            plain_text = "\n".join(s["text"] for s in lrc_lines if s.get("text"))
            self._log(f"  Parsed {len(lrc_lines)} lyric lines")
            self._log(f"  Loading Whisper model '{self.whisper_model}'...")

            import stable_whisper
            model = stable_whisper.load_model(self.whisper_model)
            self._log("  Model loaded. Running forced alignment on vocals...\n")
            self.progress.emit(58)

            result = model.align(str(vocals_path), plain_text,
                                 language=self.language)
            self._log("  Alignment complete!")
            self.progress.emit(72)

            # ── Remap word timestamps back onto original LRC lines ──
            self._log("  Remapping words to original line structure...")
            all_words = []
            for seg in result.segments:
                if seg.words:
                    all_words.extend(seg.words)

            karaoke_lines = []
            word_idx = 0
            for lrc_line in lrc_lines:
                orig_text = lrc_line["text"]
                orig_words_raw = orig_text.split()
                line_words = []

                # Greedily match aligned words to this original line
                remaining = len(orig_words_raw)
                matched = 0
                while matched < remaining and word_idx < len(all_words):
                    line_words.append(all_words[word_idx])
                    word_idx += 1
                    matched += 1

                if line_words:
                    karaoke_lines.append({
                        "text": orig_text,
                        "start": line_words[0].start,
                        "end": line_words[-1].end,
                        "words": line_words,
                    })
                else:
                    # Fallback: use original LRC timestamp
                    karaoke_lines.append({
                        "text": orig_text,
                        "start": lrc_line["start"],
                        "end": lrc_line["start"] + 3.0,
                        "words": [],
                    })

            self._log(f"  Mapped {word_idx} words across {len(karaoke_lines)} lines")
            self.progress.emit(75)

            # ── Step 4: Build karaoke video with ffmpeg ──
            self._step_header(4, 5, "Building karaoke video (ffmpeg)...")
            self.progress.emit(78)

            final_dir = Path(self.output_dir) / song_name
            final_dir.mkdir(parents=True, exist_ok=True)

            # Write the ASS subtitle file with custom font and resolution
            ass_path = work_dir / f"{song_name}.ass"
            res_parts = self.resolution.split("x")
            res_x, res_y = int(res_parts[0]), int(res_parts[1])
            # Scale font size to resolution
            font_size = max(36, int(60 * res_y / 1080))
            AlignmentWorker._write_karaoke_ass(
                karaoke_lines, str(ass_path),
                font_name=self.font_name, font_size=font_size,
                res_x=res_x, res_y=res_y)
            self._log(f"  Generated ASS subtitle: {ass_path.name}")

            # Write word-level LRC preserving original lines
            lrc_out_path = final_dir / f"{song_name}_karaoke.lrc"
            AlignmentWorker._write_word_lrc_from_lines(
                karaoke_lines, str(lrc_out_path))
            self._log(f"  ✓ {lrc_out_path.name}")

            # Copy original LRC
            import shutil
            orig_lrc = final_dir / f"{song_name}_original.lrc"
            shutil.copy2(str(lrc_file), str(orig_lrc))
            self._log(f"  ✓ {orig_lrc.name}")

            self.progress.emit(82)

            # ── Step 5: Render MP4 with burned-in karaoke subs ──
            self._step_header(5, 5, "Rendering karaoke MP4...")

            output_mp4 = final_dir / f"{song_name}_karaoke.mp4"

            # Detect available encoders
            self._log("  Checking available ffmpeg encoders...")
            try:
                enc_check = subprocess.run(
                    ["ffmpeg", "-encoders"], capture_output=True, text=True)
                enc_list = enc_check.stdout
            except Exception:
                enc_list = ""

            if "libx264" in enc_list:
                v_codec = ["libx264", "-preset", "medium", "-crf", "23"]
                self._log("  Video encoder: libx264")
            elif "libx265" in enc_list:
                v_codec = ["libx265", "-preset", "medium", "-crf", "28"]
                self._log("  Video encoder: libx265")
            elif "libsvtav1" in enc_list:
                v_codec = ["libsvtav1", "-crf", "30"]
                self._log("  Video encoder: libsvtav1")
            else:
                v_codec = ["mpeg4", "-q:v", "5"]
                self._log("  Video encoder: mpeg4 (fallback)")

            if "aac" in enc_list:
                a_codec = ["aac", "-b:a", f"{self.mp3_bitrate}k"]
            elif "libmp3lame" in enc_list:
                a_codec = ["libmp3lame", "-b:a", f"{self.mp3_bitrate}k"]
            elif "libvorbis" in enc_list:
                a_codec = ["libvorbis", "-b:a", f"{self.mp3_bitrate}k"]
                output_mp4 = output_mp4.with_suffix(".mkv")
            else:
                a_codec = ["copy"]
                self._log("  Audio encoder: copy (no encoder found)")

            res = self.resolution
            # Build filter string — use the file= syntax for ass filter
            # to handle special characters in paths
            ass_filter = f"ass=filename='{str(ass_path)}'"

            cmd = [
                "ffmpeg", "-y",
                # Black background video
                "-f", "lavfi", "-i",
                f"color=c=black:s={res}:r=30:d=9999",
                # Instrumental audio
                "-i", str(no_vocals_path),
                # Burn in ASS subtitles
                "-vf", ass_filter,
                # Match video duration to audio
                "-shortest",
                # Video codec
                "-c:v"] + v_codec + [
                "-pix_fmt", "yuv420p",
                # Audio codec
                "-c:a"] + a_codec + [
                str(output_mp4),
            ]

            if not self._run_cmd(cmd, env=env):
                if self._cancelled:
                    self.finished.emit(False, "Cancelled.")
                else:
                    self.finished.emit(False,
                        "FFmpeg video rendering failed. "
                        "Check that ffmpeg is from RPM Fusion "
                        "(sudo dnf install ffmpeg --allowerasing).")
                return

            self.progress.emit(95)

            # Cleanup temp files
            self._log(f"\n  Cleaning up working files...")
            shutil.rmtree(str(work_dir), ignore_errors=True)

            self.progress.emit(100)
            self.finished.emit(True,
                f"Done! Karaoke video saved to: {output_mp4}")

        except ImportError:
            self.finished.emit(False,
                "stable-ts not installed. Run: pip install stable-ts")
        except Exception as e:
            self.finished.emit(False, f"Error: {e}")

    def cancel(self):
        self._cancelled = True
        if self._process and self._process.poll() is None:
            self._process.terminate()


# ─── Karaoke Tab ──────────────────────────────────────────────────────────────

class KaraokeTab(QWidget):
    def __init__(self, log_box, progress_bar, status_label):
        super().__init__()
        self.log_box = log_box
        self.progress_bar = progress_bar
        self.status_label = status_label
        self.worker = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # ── Info ──
        info = QLabel(
            "One-click karaoke: paste an Apple Music URL → downloads the song, "
            "separates vocals, aligns lyrics word-by-word, and renders a karaoke "
            "MP4 video with the instrumental track and highlighted lyrics.")
        info.setWordWrap(True)
        info.setStyleSheet("color: #71717a; font-size: 11px; padding: 4px 0;")
        layout.addWidget(info)

        # ── URL Input ──
        url_group = QGroupBox("Apple Music URL")
        ul = QVBoxLayout(url_group)
        self.url_entry = QLineEdit()
        self.url_entry.setPlaceholderText(
            "Paste Apple Music song URL (single track works best)...")
        ul.addWidget(self.url_entry)
        layout.addWidget(url_group)

        # ── Options ──
        opts = QHBoxLayout()
        opts.setSpacing(10)

        # Alignment model
        model_group = QGroupBox("Whisper Model")
        ml = QVBoxLayout(model_group)
        self.model_combo = QComboBox()
        self.model_combo.addItems(["tiny", "base", "small", "medium", "large-v3"])
        self.model_combo.setCurrentIndex(2)
        self.model_combo.setToolTip(
            "tiny: fastest, least accurate\n"
            "base: fast, decent\n"
            "small: good balance (recommended)\n"
            "medium: better accuracy, slower\n"
            "large-v3: best accuracy, slowest")
        ml.addWidget(self.model_combo)

        lang_row = QHBoxLayout()
        lang_row.addWidget(QLabel("Language:"))
        self.lang_entry = QLineEdit("en")
        self.lang_entry.setFixedWidth(60)
        lang_row.addWidget(self.lang_entry)
        lang_row.addStretch()
        ml.addLayout(lang_row)
        opts.addWidget(model_group)

        # MP3 Quality & Resolution
        quality_group = QGroupBox("Video Output")
        ql = QVBoxLayout(quality_group)

        res_row = QHBoxLayout()
        res_row.addWidget(QLabel("Resolution:"))
        self.res_combo = QComboBox()
        self.res_combo.addItems(["1280x720", "1920x1080", "3840x2160"])
        self.res_combo.setCurrentIndex(1)
        self.res_combo.setToolTip("720p, 1080p, or 4K")
        res_row.addWidget(self.res_combo)
        res_row.addStretch()
        ql.addLayout(res_row)

        font_row = QHBoxLayout()
        font_row.addWidget(QLabel("Font:"))
        self.font_combo = QComboBox()
        self.font_combo.setEditable(True)
        self.font_combo.addItems([
            "Arial", "Helvetica", "Verdana", "Roboto",
            "Open Sans", "Montserrat", "Lato", "Oswald",
            "Noto Sans", "DejaVu Sans", "Liberation Sans",
            "Ubuntu", "Cantarell",
        ])
        self.font_combo.setToolTip(
            "Font name for lyrics. Must be installed on your system.\n"
            "Type a custom name or pick from the list.")
        font_row.addWidget(self.font_combo, stretch=1)
        font_browse = QPushButton("System Fonts")
        font_browse.setFixedWidth(100)
        font_browse.clicked.connect(self._list_fonts)
        font_row.addWidget(font_browse)
        ql.addLayout(font_row)

        bitrate_row = QHBoxLayout()
        bitrate_row.addWidget(QLabel("Audio bitrate:"))
        self.bitrate_combo = QComboBox()
        self.bitrate_combo.addItems(["128", "192", "256", "320"])
        self.bitrate_combo.setCurrentIndex(3)
        bitrate_row.addWidget(self.bitrate_combo)
        bitrate_row.addWidget(QLabel("kbps"))
        bitrate_row.addStretch()
        ql.addLayout(bitrate_row)
        opts.addWidget(quality_group)

        # Pipeline
        pipe_group = QGroupBox("Environment")
        pl = QVBoxLayout(pipe_group)
        self.hsa_check = QCheckBox("HSA_OVERRIDE_GFX_VERSION = 10.3.0")
        self.hsa_check.setChecked(True)
        self.hsa_check.setToolTip("Required for AMD RDNA2 GPUs")
        pl.addWidget(self.hsa_check)
        opts.addWidget(pipe_group)

        layout.addLayout(opts)

        # ── Cookies ──
        cookie_group = QGroupBox("Cookies File")
        cl = QHBoxLayout(cookie_group)
        self.cookie_entry = QLineEdit()
        default_cookie = str(Path.home() / ".gamdl" / "cookies.txt")
        if not Path(default_cookie).exists():
            default_cookie = "cookies.txt"
        self.cookie_entry.setText(default_cookie)
        cl.addWidget(self.cookie_entry, stretch=1)
        cookie_browse = QPushButton("Browse")
        cookie_browse.clicked.connect(self._browse_cookies)
        cl.addWidget(cookie_browse)
        layout.addWidget(cookie_group)

        # ── Output Dir ──
        out_group = QGroupBox("Output Directory")
        ol = QHBoxLayout(out_group)
        self.out_entry = QLineEdit(str(Path.home() / "Karaoke"))
        ol.addWidget(self.out_entry, stretch=1)
        out_browse = QPushButton("Browse")
        out_browse.clicked.connect(self._browse_output)
        ol.addWidget(out_browse)
        layout.addWidget(out_group)

        # ── Action Row ──
        act = QHBoxLayout()
        act.addStretch()
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setObjectName("stopBtn")
        self.stop_btn.clicked.connect(self._stop)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setFixedWidth(100)
        act.addWidget(self.stop_btn)
        self.go_btn = QPushButton("Create Karaoke")
        self.go_btn.setObjectName("actionBtn")
        self.go_btn.clicked.connect(self._start)
        self.go_btn.setFixedWidth(160)
        act.addWidget(self.go_btn)
        layout.addLayout(act)

    def _list_fonts(self):
        """Populate font combo with fonts found on the system via fc-list."""
        try:
            result = subprocess.run(
                ["fc-list", "--format", "%{family}\n"],
                capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                fonts = sorted(set(
                    f.split(",")[0].strip()
                    for f in result.stdout.strip().splitlines()
                    if f.strip()
                ))
                current = self.font_combo.currentText()
                self.font_combo.clear()
                self.font_combo.addItems(fonts)
                idx = self.font_combo.findText(current)
                if idx >= 0:
                    self.font_combo.setCurrentIndex(idx)
                self.status_label.setText(f"Found {len(fonts)} system fonts.")
        except Exception:
            self.status_label.setText("Could not list fonts (fc-list not found).")

    def _browse_cookies(self):
        f, _ = QFileDialog.getOpenFileName(
            self, "Select Cookies File", "",
            "Text Files (*.txt);;All Files (*)")
        if f:
            self.cookie_entry.setText(f)

    def _browse_output(self):
        d = QFileDialog.getExistingDirectory(self, "Output Directory",
                                             self.out_entry.text())
        if d:
            self.out_entry.setText(d)

    def _start(self):
        url = self.url_entry.text().strip()
        if not url or "apple.com" not in url:
            self.status_label.setText("Please enter a valid Apple Music URL.")
            return

        env_vars = {}
        if self.hsa_check.isChecked():
            env_vars["HSA_OVERRIDE_GFX_VERSION"] = "10.3.0"

        self.log_box.clear()
        self.progress_bar.setValue(0)
        self.status_label.setText("Creating karaoke — this may take a few minutes...")
        self._set_running(True)

        self.worker = KaraokeWorker(
            url=url,
            output_dir=self.out_entry.text(),
            cookies_path=self.cookie_entry.text(),
            whisper_model=self.model_combo.currentText(),
            language=self.lang_entry.text().strip() or "en",
            mp3_bitrate=self.bitrate_combo.currentText(),
            resolution=self.res_combo.currentText(),
            font_name=self.font_combo.currentText().strip() or "Arial",
            env_vars=env_vars,
        )
        self.worker.progress.connect(lambda v: self.progress_bar.setValue(int(v)))
        self.worker.log_output.connect(self._on_log)
        self.worker.finished.connect(self._on_finished)
        self.worker.start()

    def _stop(self):
        if self.worker:
            self.worker.cancel()
            self.status_label.setText("Stopping...")

    def _on_log(self, text):
        self.log_box.append(text)
        sb = self.log_box.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _on_finished(self, ok, msg):
        self._set_running(False)
        self.status_label.setText(msg)
        if ok:
            self.progress_bar.setValue(100)

    def _set_running(self, running):
        self.go_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)


# ─── Main Window ──────────────────────────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Music Toolkit")
        self.setMinimumSize(780, 820)
        self.resize(780, 900)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(6)

        # ── Header ──
        title = QLabel("Music Toolkit")
        title.setObjectName("title")
        layout.addWidget(title)
        subtitle = QLabel(
            "Stem separation  ·  Apple Music downloads  ·  "
            "Lyrics alignment  ·  One-click karaoke")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)
        layout.addSpacing(8)

        # ── Shared widgets ──
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(6)
        self.progress_bar.setTextVisible(False)

        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("statusLabel")

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setMinimumHeight(100)
        self.log_box.setMaximumHeight(180)

        # ── Tabs ──
        self.tabs = QTabWidget()
        self.demucs_tab = DemucsTab(self.log_box, self.progress_bar,
                                    self.status_label)
        self.gamdl_tab = GamdlTab(self.log_box, self.progress_bar,
                                  self.status_label)
        self.align_tab = AlignmentTab(self.log_box, self.progress_bar,
                                      self.status_label)
        self.karaoke_tab = KaraokeTab(self.log_box, self.progress_bar,
                                      self.status_label)
        self.tabs.addTab(self.demucs_tab, "🎵  Stems")
        self.tabs.addTab(self.gamdl_tab, "🍎  Apple Music")
        self.tabs.addTab(self.align_tab, "🎤  Align Lyrics")
        self.tabs.addTab(self.karaoke_tab, "🎶  Karaoke")
        layout.addWidget(self.tabs)

        # ── Shared status area ──
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.status_label)
        layout.addWidget(self.log_box)


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    app.setApplicationName("Music Toolkit")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
