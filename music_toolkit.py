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
    QDialog, QDialogButtonBox, QSplitter,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont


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

            # Free model and VRAM
            del model
            import torch, gc
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            gc.collect()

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
                ass_path = str(Path(self.output_dir) / f"{stem_name}.ass")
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
        finally:
            try:
                import torch, gc
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                gc.collect()
            except Exception:
                pass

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
    def _hex_to_ass(hex_color, alpha=0):
        """Convert #RRGGBB hex to ASS &HAABBGGRR format."""
        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        return f"&H{alpha:02X}{b:02X}{g:02X}{r:02X}"

    @staticmethod
    def _write_karaoke_ass(lines_data, path, font_name="Arial", font_size=60,
                           res_x=1920, res_y=1080,
                           font_color="#FFFFFF", highlight_color="#FFD400"):
        r"""Write ASS karaoke with 2 visible lines: active + upcoming.

        Parenthesized lines (backing vocals / ad-libs) are displayed
        simultaneously with their parent main line in a smaller, italic
        style below the active position, rather than taking their own slot.
        """
        if not lines_data:
            Path(path).write_text("", encoding="utf-8")
            return

        h2a = AlignmentWorker._hex_to_ass
        # Primary = text color, Secondary = highlight (karaoke fill) color
        primary_color = h2a(font_color, 0)
        highlight_ass = h2a(highlight_color, 0)
        # Dimmed versions for upcoming/backing
        primary_dimmed = h2a(font_color, 0x55)
        highlight_dimmed = h2a(highlight_color, 0x40)
        outline_color = "&H00000000"
        shadow_color = "&H80000000"

        center_x = res_x // 2
        active_y = int(res_y * 0.40)
        backing_y = int(res_y * 0.48)
        next_y = int(res_y * 0.56)
        scroll_dist = next_y - active_y
        exit_y = active_y - scroll_dist
        transition_dur = 0.8
        min_transition = 0.25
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
            f"{highlight_ass},{primary_color},"
            f"{outline_color},{shadow_color},-1,0,0,0,"
            "100,100,0,0,1,3,1,"
            "8,0,0,0,1\n"
            f"Style: Backing,{font_name},{int(font_size * 0.65)},"
            f"{highlight_dimmed},{primary_dimmed},"
            f"{outline_color},&H60000000,0,-1,0,0,"
            "100,100,0,0,1,2,0,"
            "8,0,0,0,1\n"
            f"Style: Upcoming,{font_name},{int(font_size * 0.85)},"
            f"{primary_dimmed},{primary_dimmed},"
            f"{outline_color},&H60000000,0,0,0,0,"
            "100,100,0,0,1,2,0,"
            "8,0,0,0,1\n"
            "\n"
            "[Events]\n"
            "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
        )

        fmt = AlignmentWorker._fmt_ass_ts

        # ── Pre-process: classify lines as main or backing ──
        # A line is "backing" if its text is wrapped in parentheses
        # Backing lines get attached to the previous main line
        paren_re = re.compile(r'^\s*[\(\[\{].*[\)\]\}]\s*$')

        main_lines = []    # indices into lines_data for main lines
        backing_map = {}   # main_index -> [list of backing line indices]

        last_main = None
        for i, line in enumerate(lines_data):
            text = line["text"].strip()
            if paren_re.match(text) and last_main is not None:
                # This is a backing vocal for the previous main line
                if last_main not in backing_map:
                    backing_map[last_main] = []
                backing_map[last_main].append(i)
            else:
                main_lines.append(i)
                last_main = i

        events = []
        n_main = len(main_lines)

        def build_karaoke(line):
            """Build \\kf tagged text for a line.

            \\kf tags are sequential — each starts when the previous ends.
            We make them relative to the line start so highlighting begins
            immediately, with no gap at the beginning or between words.
            """
            words = line.get("words", [])
            plain = line["text"]
            if not words:
                dur_cs = max(1, int((line["end"] - line["start"]) * 100))
                return f"{{\\kf{dur_cs}}}{plain}"

            line_start = line["start"]
            k = ""
            cursor = line_start  # where the next \kf should start

            for i, w in enumerate(words):
                # If there's a gap before this word, assign it to this word
                # (absorb the gap so highlighting doesn't stall)
                word_start = w.start
                word_end = w.end

                # For the first word, always start from line_start
                if i == 0:
                    word_start = line_start

                # Duration from cursor to this word's end
                dur = word_end - cursor
                dur_cs = max(1, int(dur * 100))
                k += f"{{\\kf{dur_cs}}}{w.word}"
                cursor = word_end

            return k.strip()

        for mi, idx in enumerate(main_lines):
            line = lines_data[idx]
            line_start = line["start"]
            line_end = line["end"]
            plain = line["text"]
            k_text = build_karaoke(line)

            # Find the previous main line (for transition)
            prev_idx = main_lines[mi - 1] if mi > 0 else None
            prev_line = lines_data[prev_idx] if prev_idx is not None else None

            # ── 1. Scroll into active position ──
            if mi == 0:
                appear = max(0, line_start - 2.0)
                events.append(
                    f"Dialogue: 2,"
                    f"{fmt(appear)},{fmt(line_start)},"
                    f"Active,,0,0,0,,"
                    f"{{\\pos({center_x},{active_y})"
                    f"\\fad(800,0)\\an8}}{plain}")
            else:
                prev_end = prev_line["end"]
                prev_plain = prev_line["text"]

                available = line_start - prev_end
                t_dur = min(transition_dur, available)
                t_dur = max(t_dur, min_transition)
                scroll_end = prev_end + t_dur
                scroll_end = min(scroll_end, line_start)
                t_dur = scroll_end - prev_end
                fade_out_ms = int(t_dur * 1000)

                # Outgoing
                events.append(
                    f"Dialogue: 1,"
                    f"{fmt(prev_end)},{fmt(scroll_end)},"
                    f"Active,,0,0,0,,"
                    f"{{\\move({center_x},{active_y}"
                    f",{center_x},{exit_y})"
                    f"\\fad(0,{fade_out_ms})\\an8}}{prev_plain}")

                # Incoming
                events.append(
                    f"Dialogue: 2,"
                    f"{fmt(prev_end)},{fmt(scroll_end)},"
                    f"Active,,0,0,0,,"
                    f"{{\\move({center_x},{next_y}"
                    f",{center_x},{active_y})\\an8}}{plain}")

                if scroll_end < line_start - 0.02:
                    events.append(
                        f"Dialogue: 2,"
                        f"{fmt(scroll_end)},{fmt(line_start)},"
                        f"Active,,0,0,0,,"
                        f"{{\\pos({center_x},{active_y})\\an8}}{plain}")

            # ── 2. Active: stationary with karaoke ──
            events.append(
                f"Dialogue: 3,"
                f"{fmt(line_start)},{fmt(line_end)},"
                f"Active,,0,0,0,,"
                f"{{\\pos({center_x},{active_y})\\an8}}{k_text}")

            # ── 3. Backing vocals overlay ──
            if idx in backing_map:
                for bi in backing_map[idx]:
                    bline = lines_data[bi]
                    b_start = bline["start"]
                    b_end = bline["end"]
                    b_k_text = build_karaoke(bline)
                    events.append(
                        f"Dialogue: 2,"
                        f"{fmt(b_start)},{fmt(b_end)},"
                        f"Backing,,0,0,0,,"
                        f"{{\\pos({center_x},{backing_y})"
                        f"\\fad(300,300)\\an8}}{b_k_text}")

            # ── 4. Exit scroll for last main line ──
            if mi == n_main - 1:
                last_dur = max(min_transition, transition_dur)
                fade_ms = int(last_dur * 1000)
                events.append(
                    f"Dialogue: 1,"
                    f"{fmt(line_end)},{fmt(line_end + last_dur)},"
                    f"Active,,0,0,0,,"
                    f"{{\\move({center_x},{active_y}"
                    f",{center_x},{exit_y})"
                    f"\\fad(0,{fade_ms})\\an8}}{plain}")

            # ── 5. Upcoming preview (next main line, skip backing) ──
            if mi + 1 < n_main:
                next_main_line = lines_data[main_lines[mi + 1]]
                next_plain = next_main_line["text"]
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
    # Emits list of (audio_path, lrc_path) after download for editing
    lyrics_ready = pyqtSignal(list)

    def __init__(self, urls, output_dir, cookies_path, whisper_model,
                 language, mp3_bitrate, resolution, font_name,
                 font_color, highlight_color, bg_color,
                 separator_model, env_vars, edit_lyrics=False):
        super().__init__()
        self.urls = urls
        self.output_dir = output_dir
        self.cookies_path = cookies_path
        self.whisper_model = whisper_model
        self.language = language
        self.mp3_bitrate = mp3_bitrate
        self.resolution = resolution
        self.font_name = font_name
        self.font_color = font_color
        self.highlight_color = highlight_color
        self.bg_color = bg_color
        self.separator_model = separator_model
        self.env_vars = env_vars
        self.edit_lyrics = edit_lyrics
        self._process = None
        self._cancelled = False
        self._resume_event = __import__('threading').Event()
        if not edit_lyrics:
            self._resume_event.set()  # no pause needed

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
            import shutil
            env = os.environ.copy()
            env.update(self.env_vars)

            work_dir = Path(self.output_dir) / "_karaoke_work"
            work_dir.mkdir(parents=True, exist_ok=True)
            dl_dir = work_dir / "download"

            total_urls = len(self.urls)

            # ══════════════════════════════════════════════════════════
            #  Phase 1: Download all URLs
            # ══════════════════════════════════════════════════════════
            self._log(f"\n{'═' * 60}")
            self._log(f"  Phase 1: Downloading {total_urls} URL(s) from Apple Music")
            self._log(f"{'═' * 60}\n")
            self.progress.emit(1)

            for ui, url in enumerate(self.urls):
                if self._cancelled:
                    self.finished.emit(False, "Cancelled.")
                    return
                self._log(f"\n  [{ui + 1}/{total_urls}] {url}")
                url_dl_dir = dl_dir / f"url_{ui}"

                base_cmd = ["gamdl"]
                if self.cookies_path:
                    base_cmd.extend(["--cookies-path", self.cookies_path])
                base_cmd.extend(["--output-path", str(url_dl_dir)])
                base_cmd.extend(["--synced-lyrics-format", "lrc"])
                base_cmd.append("--overwrite")

                # Try AAC 256kbps first; fall back to default if unavailable
                cmd = base_cmd + ["--song-codec", "aac", url]
                if not self._run_cmd(cmd):
                    if self._cancelled:
                        self.finished.emit(False, "Cancelled.")
                        return
                    self._log(f"  AAC not available, retrying with default codec...")
                    cmd = base_cmd + [url]
                    if not self._run_cmd(cmd):
                        if self._cancelled:
                            self.finished.emit(False, "Cancelled.")
                            return
                        self._log(f"  WARNING: Download failed for URL {ui + 1}, skipping.")
                        continue

            self.progress.emit(10)

            # ── Find all audio + LRC pairs ──
            songs = []  # list of (audio_path, lrc_path)
            audio_exts = {".m4a", ".mp3", ".flac", ".wav", ".ogg"}
            for audio_file in sorted(dl_dir.rglob("*")):
                if audio_file.suffix.lower() in audio_exts:
                    # Look for matching LRC (same stem, same directory)
                    lrc_file = audio_file.with_suffix(".lrc")
                    if lrc_file.exists():
                        songs.append((audio_file, lrc_file))
                    else:
                        # Try finding any LRC in the same directory
                        lrc_files = list(audio_file.parent.glob("*.lrc"))
                        if lrc_files:
                            songs.append((audio_file, lrc_files[0]))
                        else:
                            self._log(f"  ⚠ No LRC for: {audio_file.name} — skipping")

            if not songs:
                self.finished.emit(False,
                    "No songs with synced lyrics found. "
                    "Check that the songs have lyrics on Apple Music.")
                return

            self._log(f"\n  Found {len(songs)} song(s) with lyrics.")
            total_songs = len(songs)

            # ── Pause for lyrics editing if requested ──
            if self.edit_lyrics:
                self._log("\n  ⏸ Pausing for lyrics review/editing...")
                self.lyrics_ready.emit(
                    [(str(a), str(l)) for a, l in songs])
                self._resume_event.wait()
                if self._cancelled:
                    self.finished.emit(False, "Cancelled.")
                    return
                # Re-read LRC files (user may have edited them)
                self._log("  ▶ Resuming — lyrics accepted.")

            # Detect ffmpeg encoders once
            self._log("  Checking ffmpeg encoders...")
            try:
                enc_check = subprocess.run(
                    ["ffmpeg", "-encoders"], capture_output=True, text=True)
                enc_list = enc_check.stdout
            except Exception:
                enc_list = ""

            if "libx264" in enc_list:
                v_codec = ["libx264", "-preset", "medium", "-crf", "23"]
            elif "libx265" in enc_list:
                v_codec = ["libx265", "-preset", "medium", "-crf", "28"]
            elif "libsvtav1" in enc_list:
                v_codec = ["libsvtav1", "-crf", "30"]
            else:
                v_codec = ["mpeg4", "-q:v", "5"]

            if "aac" in enc_list:
                a_codec = ["aac", "-b:a", f"{self.mp3_bitrate}k"]
            elif "libmp3lame" in enc_list:
                a_codec = ["libmp3lame", "-b:a", f"{self.mp3_bitrate}k"]
            elif "libvorbis" in enc_list:
                a_codec = ["libvorbis", "-b:a", f"{self.mp3_bitrate}k"]
            else:
                a_codec = ["copy"]

            res_parts = self.resolution.split("x")
            res_x, res_y = int(res_parts[0]), int(res_parts[1])
            font_size = max(36, int(60 * res_y / 1080))

            # ══════════════════════════════════════════════════════════
            #  Phase 2: Process each song
            # ══════════════════════════════════════════════════════════
            completed = 0
            failed = 0

            for si, (audio_file, lrc_file) in enumerate(songs):
                if self._cancelled:
                    self.finished.emit(False,
                        f"Cancelled after {completed}/{total_songs} songs.")
                    return

                song_name = audio_file.stem
                # Try to get Artist - Title from audio metadata
                try:
                    probe = subprocess.run(
                        ["ffprobe", "-v", "quiet", "-print_format", "json",
                         "-show_entries", "format_tags=artist,title",
                         str(audio_file)],
                        capture_output=True, text=True, timeout=10)
                    if probe.returncode == 0:
                        import json
                        meta = json.loads(probe.stdout)
                        tags = meta.get("format", {}).get("tags", {})
                        # Tags may be case-insensitive
                        artist = tags.get("artist") or tags.get("ARTIST", "")
                        title = tags.get("title") or tags.get("TITLE", "")
                        if artist and title:
                            song_name = f"{artist} - {title}"
                        elif title:
                            song_name = title
                except Exception:
                    pass
                # Sanitize for filesystem (keep apostrophes, they're fine on Linux)
                song_name = re.sub(r'[<>:"/\\|?*]', '_', song_name).strip()

                # Per-song progress: 10% to 95%, divided among songs
                song_base = 10 + (85 * si / total_songs)
                song_span = 85 / total_songs

                self._log(f"\n{'━' * 60}")
                self._log(f"  Song {si + 1}/{total_songs}: {song_name}")
                self._log(f"{'━' * 60}")
                self._log(f"  Audio: {audio_file.name}")
                self._log(f"  Lyrics: {lrc_file.name}")

                try:
                    # ── Step A: Separate stems ──
                    self._log(f"\n  [A] Separating vocals & instrumental...")
                    sep_dir = work_dir / f"separated_{si}"
                    sep_dir.mkdir(parents=True, exist_ok=True)

                    # audio-separator (soundfile) can't read m4a/aac
                    # directly — convert to wav first if needed
                    sep_input = audio_file
                    if audio_file.suffix.lower() in (".m4a", ".aac", ".mp3",
                                                      ".ogg", ".opus", ".wma"):
                        wav_path = work_dir / f"input_{si}.wav"
                        conv_cmd = [
                            "ffmpeg", "-y", "-i", str(audio_file),
                            "-acodec", "pcm_s16le", "-ar", "44100",
                            str(wav_path),
                        ]
                        self._log(f"  Converting {audio_file.suffix} → WAV "
                                  f"for separator...")
                        if not self._run_cmd(conv_cmd, env=env):
                            self._log(f"  ✗ FFmpeg conversion failed for "
                                      f"{song_name}, skipping.")
                            failed += 1
                            continue
                        sep_input = wav_path

                    cmd = [
                        "audio-separator", str(sep_input),
                        "-m", self.separator_model,
                        "--output_dir", str(sep_dir),
                        "--output_format", "WAV",
                        "--normalization", "0.9",
                    ]

                    self.progress.emit(song_base + song_span * 0.05)
                    if not self._run_cmd(cmd, env=env):
                        self._log(f"  ✗ Separation failed for {song_name}, skipping.")
                        failed += 1
                        continue
                    self.progress.emit(song_base + song_span * 0.35)

                    # audio-separator outputs:
                    #   {stem}_(Vocals)_{model}.wav
                    #   {stem}_(Instrumental)_{model}.wav
                    vocals_path = None
                    no_vocals_path = None
                    for f in sep_dir.iterdir():
                        fn = f.name.lower()
                        if "(vocals)" in fn and f.suffix.lower() == ".wav":
                            vocals_path = f
                        elif ("(instrumental)" in fn or "(no_vocals)" in fn
                              or "no_vocals" in fn) and f.suffix.lower() == ".wav":
                            no_vocals_path = f

                    # Fallback: if model outputs "Other" instead of "Instrumental"
                    if not no_vocals_path:
                        for f in sep_dir.iterdir():
                            fn = f.name.lower()
                            if "(vocals)" not in fn and f.suffix.lower() == ".wav":
                                no_vocals_path = f

                    if not vocals_path or not no_vocals_path:
                        self._log(f"  ✗ Separated files not found for {song_name}, skipping.")
                        failed += 1
                        continue

                    # ── Step B: Align lyrics ──
                    self._log(f"\n  [B] Aligning lyrics word-by-word...")
                    lyrics_text = lrc_file.read_text(encoding="utf-8")
                    lrc_lines = AlignmentWorker._parse_lrc(lyrics_text)
                    if not lrc_lines:
                        self._log(f"  ✗ No lyrics parsed for {song_name}, skipping.")
                        failed += 1
                        continue

                    plain_text = "\n".join(
                        s["text"] for s in lrc_lines if s.get("text"))
                    self._log(f"  Parsed {len(lrc_lines)} lyric lines")

                    import stable_whisper
                    self._log(f"  Loading Whisper model '{self.whisper_model}'...")
                    model = stable_whisper.load_model(self.whisper_model)
                    self._log("  Aligning...")
                    self.progress.emit(song_base + song_span * 0.45)

                    result = model.align(str(vocals_path), plain_text,
                                         language=self.language)
                    self._log("  Alignment complete!")

                    # Free model VRAM
                    del model
                    import torch, gc
                    if torch.cuda.is_available():
                        torch.cuda.empty_cache()
                    gc.collect()
                    self.progress.emit(song_base + song_span * 0.60)

                    # ── Remap words to original lines ──
                    # 1. Match by word count with token-split fallback
                    # 2. Anchor to original LRC timestamps when stable-ts
                    #    misplaces a line (>2s drift from original time)
                    all_words = []
                    for seg in result.segments:
                        if seg.words:
                            all_words.extend(seg.words)

                    def _strip(s):
                        return re.sub(r'[^a-z0-9]', '', s.lower())

                    karaoke_lines = []
                    word_idx = 0
                    prev_end = 0.0
                    for li, lrc_line in enumerate(lrc_lines):
                        orig_text = lrc_line["text"]
                        orig_words = orig_text.split()
                        n_orig = len(orig_words)
                        lrc_start = lrc_line["start"]
                        line_words = []

                        # Take n_orig words as baseline
                        for _ in range(n_orig):
                            if word_idx < len(all_words):
                                line_words.append(all_words[word_idx])
                                word_idx += 1

                        # If stable-ts split tokens, consume extras
                        orig_stripped = _strip(orig_text)
                        got_stripped = _strip(
                            " ".join(w.word for w in line_words))
                        extras = 0
                        while (len(got_stripped) < len(orig_stripped) - 2
                               and word_idx < len(all_words)
                               and extras < 3):
                            line_words.append(all_words[word_idx])
                            got_stripped = _strip(
                                " ".join(w.word for w in line_words))
                            word_idx += 1
                            extras += 1

                        if line_words:
                            aligned_start = line_words[0].start
                            aligned_end = line_words[-1].end

                            drift = aligned_start - lrc_start
                            self._log(f"    L{li:02d} lrc={lrc_start:.2f}s "
                                      f"align={aligned_start:.2f}s "
                                      f"drift={drift:+.2f}s "
                                      f"words={len(line_words)}/{n_orig} "
                                      f"'{orig_text[:40]}'")

                            if abs(drift) > 2.0:
                                self._log(f"         ↳ Re-anchoring (drift {drift:+.2f}s)")
                                for w in line_words:
                                    w.start = w.start - drift
                                    w.end = w.end - drift
                                aligned_start = line_words[0].start
                                aligned_end = line_words[-1].end

                            # ── Sanitize word timestamps within line ──
                            # Determine the expected time window for this line
                            next_lrc_ts = (lrc_lines[li + 1]["start"]
                                           if li + 1 < len(lrc_lines)
                                           else None)
                            line_deadline = (next_lrc_ts if next_lrc_ts
                                             else aligned_start + 10.0)
                            # Words should fall between aligned_start and
                            # line_deadline. Flag any that jump outside.
                            needs_fix = False
                            for wi, w in enumerate(line_words):
                                if (w.start < aligned_start - 0.5
                                        or w.start > line_deadline
                                        or w.end > line_deadline + 2.0):
                                    needs_fix = True
                                    break
                                # Check for huge gap to next word
                                if wi < len(line_words) - 1:
                                    nw = line_words[wi + 1]
                                    if nw.start - w.end > 5.0:
                                        needs_fix = True
                                        break
                            # Also check if all words are bunched (same time)
                            if len(line_words) > 2:
                                unique_starts = len(set(
                                    round(w.start, 2) for w in line_words))
                                if unique_starts <= 2:
                                    needs_fix = True

                            if needs_fix:
                                # Redistribute words evenly across the line
                                line_dur = line_deadline - aligned_start
                                # Use 80% of available time for words
                                word_dur = (line_dur * 0.8) / max(
                                    len(line_words), 1)
                                self._log(f"         ↳ Fixing word times "
                                          f"(redistributing {len(line_words)}"
                                          f" words over {line_dur:.1f}s)")
                                for wi, w in enumerate(line_words):
                                    w.start = aligned_start + wi * word_dur
                                    w.end = w.start + word_dur * 0.95
                                aligned_end = line_words[-1].end

                            # Also ensure line doesn't start before the
                            # previous line ends (prevent overlap)
                            if karaoke_lines:
                                prev_end = karaoke_lines[-1]["end"]
                                if aligned_start < prev_end:
                                    shift = prev_end - aligned_start + 0.05
                                    for w in line_words:
                                        w.start += shift
                                        w.end += shift
                                    aligned_start = line_words[0].start
                                    aligned_end = line_words[-1].end

                            # Ensure we don't extend past the next line
                            if next_lrc_ts and aligned_end > next_lrc_ts:
                                aligned_end = next_lrc_ts - 0.05

                            karaoke_lines.append({
                                "text": orig_text,
                                "start": aligned_start,
                                "end": aligned_end,
                                "words": line_words,
                            })
                        else:
                            # No words matched — use original LRC time
                            next_start = (lrc_lines[li + 1]["start"]
                                          if li + 1 < len(lrc_lines)
                                          else lrc_start + 3.0)
                            karaoke_lines.append({
                                "text": orig_text,
                                "start": lrc_start,
                                "end": next_start - 0.05,
                                "words": [],
                            })

                    # ── Step C: Generate ASS + LRC ──
                    self._log(f"\n  [C] Generating subtitle files...")
                    final_dir = Path(self.output_dir) / song_name
                    final_dir.mkdir(parents=True, exist_ok=True)

                    # Use a simple temp name for ASS to avoid ffmpeg
                    # filter path escaping issues with apostrophes etc.
                    ass_path = work_dir / f"subtitle_{si}.ass"
                    AlignmentWorker._write_karaoke_ass(
                        karaoke_lines, str(ass_path),
                        font_name=self.font_name, font_size=font_size,
                        res_x=res_x, res_y=res_y,
                        font_color=self.font_color,
                        highlight_color=self.highlight_color)

                    lrc_out = final_dir / f"{song_name}.lrc"
                    AlignmentWorker._write_word_lrc_from_lines(
                        karaoke_lines, str(lrc_out))

                    orig_lrc = final_dir / f"{song_name}_original.lrc"
                    shutil.copy2(str(lrc_file), str(orig_lrc))
                    self.progress.emit(song_base + song_span * 0.70)

                    # ── Step D: Render MP4 ──
                    self._log(f"\n  [D] Rendering karaoke video...")
                    output_mp4 = final_dir / f"{song_name}.mp4"
                    ass_filter = f"ass='{str(ass_path)}'"

                    cmd = [
                        "ffmpeg", "-y",
                        "-f", "lavfi", "-i",
                        f"color=c={self.bg_color}:s={self.resolution}:r=30:d=9999",
                        "-i", str(no_vocals_path),
                        "-vf", ass_filter,
                        "-shortest",
                        "-c:v"] + v_codec + [
                        "-pix_fmt", "yuv420p",
                        "-c:a"] + a_codec + [
                        str(output_mp4),
                    ]

                    if not self._run_cmd(cmd, env=env):
                        self._log(f"  ✗ FFmpeg failed for {song_name}, skipping.")
                        failed += 1
                        continue

                    self.progress.emit(song_base + song_span * 0.95)
                    completed += 1
                    self._log(f"\n  ✓ {output_mp4.name}")

                    # Clean up per-song temp files
                    shutil.rmtree(str(sep_dir), ignore_errors=True)
                    if ass_path.exists():
                        ass_path.unlink()

                except Exception as e:
                    self._log(f"  ✗ Error processing {song_name}: {e}")
                    failed += 1
                    continue

            # Final cleanup
            self._log(f"\n  Cleaning up working files...")
            shutil.rmtree(str(work_dir), ignore_errors=True)

            self.progress.emit(100)
            msg = f"Done! {completed}/{total_songs} karaoke video(s) created."
            if failed > 0:
                msg += f" ({failed} failed)"
            self.finished.emit(completed > 0, msg)

        except ImportError:
            self.finished.emit(False,
                "stable-ts not installed. Run: pip install stable-ts")
        except Exception as e:
            self.finished.emit(False, f"Error: {e}")
        finally:
            try:
                import torch, gc
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                gc.collect()
            except Exception:
                pass

    def cancel(self):
        self._cancelled = True
        self._resume_event.set()  # unblock if paused
        if self._process and self._process.poll() is None:
            self._process.terminate()

    def resume(self):
        """Resume after lyrics editing pause."""
        self._resume_event.set()


# ─── Lyrics Editor Dialog ────────────────────────────────────────────────────

class LyricsEditorDialog(QDialog):
    """Modal dialog for editing LRC lyrics before alignment."""

    def __init__(self, songs, parent=None):
        """songs: list of (audio_path, lrc_path) tuples"""
        super().__init__(parent)
        self.setWindowTitle("Edit Lyrics Before Alignment")
        self.setMinimumSize(700, 600)
        self.resize(800, 700)
        self.songs = songs
        self.editors = []  # list of (lrc_path, QTextEdit)
        self._active_editor = None  # currently visible editor

        layout = QVBoxLayout(self)

        info = QLabel(
            "Review and edit lyrics for each song below. "
            "Fix incorrect words, remove unwanted lines, etc. "
            "Timestamps in [mm:ss.xx] format will be preserved. "
            "Click Continue when ready to proceed with alignment.")
        info.setWordWrap(True)
        info.setStyleSheet("color: #a1a1aa; font-size: 11px; padding: 4px;")
        layout.addWidget(info)

        # ── Find & Replace bar ──
        fr_row = QHBoxLayout()
        fr_row.addWidget(QLabel("Find:"))
        self.find_entry = QLineEdit()
        self.find_entry.setPlaceholderText("Search text...")
        self.find_entry.returnPressed.connect(self._find_next)
        fr_row.addWidget(self.find_entry, stretch=1)

        fr_row.addWidget(QLabel("Replace:"))
        self.replace_entry = QLineEdit()
        self.replace_entry.setPlaceholderText("Replacement...")
        fr_row.addWidget(self.replace_entry, stretch=1)

        find_btn = QPushButton("Find")
        find_btn.setFixedWidth(60)
        find_btn.clicked.connect(self._find_next)
        fr_row.addWidget(find_btn)

        replace_btn = QPushButton("Replace")
        replace_btn.setFixedWidth(70)
        replace_btn.clicked.connect(self._replace_one)
        fr_row.addWidget(replace_btn)

        replace_all_btn = QPushButton("All")
        replace_all_btn.setFixedWidth(40)
        replace_all_btn.setToolTip("Replace all occurrences")
        replace_all_btn.clicked.connect(self._replace_all)
        fr_row.addWidget(replace_all_btn)

        self.match_case_check = QCheckBox("Aa")
        self.match_case_check.setToolTip("Match case")
        self.match_case_check.setFixedWidth(36)
        fr_row.addWidget(self.match_case_check)

        layout.addLayout(fr_row)

        # ── Editor(s) ──
        if len(songs) == 1:
            audio_path, lrc_path = songs[0]
            label = QLabel(f"🎵 {audio_path.stem}")
            label.setStyleSheet("font-weight: bold; font-size: 13px;")
            layout.addWidget(label)

            editor = QTextEdit()
            editor.setFont(QFont("Monospace", 10))
            editor.setPlainText(lrc_path.read_text(encoding="utf-8"))
            layout.addWidget(editor, stretch=1)
            self.editors.append((lrc_path, editor))
            self._active_editor = editor
        else:
            from PyQt6.QtWidgets import QTabWidget
            self._tabs = QTabWidget()
            for audio_path, lrc_path in songs:
                editor = QTextEdit()
                editor.setFont(QFont("Monospace", 10))
                editor.setPlainText(lrc_path.read_text(encoding="utf-8"))
                self._tabs.addTab(editor, audio_path.stem[:40])
                self.editors.append((lrc_path, editor))
            self._active_editor = self.editors[0][1]
            self._tabs.currentChanged.connect(self._on_tab_changed)
            layout.addWidget(self._tabs, stretch=1)

        # Buttons
        btn_box = QDialogButtonBox()
        continue_btn = QPushButton("Continue →")
        continue_btn.setObjectName("actionBtn")
        continue_btn.setFixedWidth(140)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedWidth(100)
        btn_box.addButton(continue_btn, QDialogButtonBox.ButtonRole.AcceptRole)
        btn_box.addButton(cancel_btn, QDialogButtonBox.ButtonRole.RejectRole)
        btn_box.accepted.connect(self.accept)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)

    def _on_tab_changed(self, idx):
        if 0 <= idx < len(self.editors):
            self._active_editor = self.editors[idx][1]

    def _get_find_flags(self):
        from PyQt6.QtGui import QTextDocument
        flags = QTextDocument.FindFlag(0)
        if self.match_case_check.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        return flags

    def _find_next(self):
        text = self.find_entry.text()
        if not text or not self._active_editor:
            return
        flags = self._get_find_flags()
        if not self._active_editor.find(text, flags):
            # Wrap around: move cursor to start and try again
            cursor = self._active_editor.textCursor()
            cursor.movePosition(cursor.MoveOperation.Start)
            self._active_editor.setTextCursor(cursor)
            self._active_editor.find(text, flags)

    def _replace_one(self):
        text = self.find_entry.text()
        replacement = self.replace_entry.text()
        if not text or not self._active_editor:
            return
        cursor = self._active_editor.textCursor()
        if cursor.hasSelection() and cursor.selectedText() == text:
            cursor.insertText(replacement)
        # Find the next occurrence
        self._find_next()

    def _replace_all(self):
        text = self.find_entry.text()
        replacement = self.replace_entry.text()
        if not text or not self._active_editor:
            return
        content = self._active_editor.toPlainText()
        if self.match_case_check.isChecked():
            count = content.count(text)
            new_content = content.replace(text, replacement)
        else:
            import re as _re
            matches = list(_re.finditer(_re.escape(text), content,
                                        _re.IGNORECASE))
            count = len(matches)
            new_content = _re.sub(_re.escape(text), replacement,
                                  content, flags=_re.IGNORECASE)
        if count > 0:
            self._active_editor.setPlainText(new_content)
            self.find_entry.setFocus()

    def save_edits(self):
        """Write edited text back to LRC files."""
        for lrc_path, editor in self.editors:
            lrc_path.write_text(editor.toPlainText(), encoding="utf-8")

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
            "One-click karaoke: paste Apple Music URLs (songs or albums) → "
            "downloads, separates vocals, aligns lyrics word-by-word, and "
            "renders karaoke MP4 videos with highlighted lyrics. "
            "Albums will process each track automatically.")
        info.setWordWrap(True)
        info.setStyleSheet("color: #71717a; font-size: 11px; padding: 4px 0;")
        layout.addWidget(info)

        # ── URL Queue ──
        url_group = QGroupBox("Apple Music URLs (songs or albums)")
        url_layout = QVBoxLayout(url_group)

        url_input_row = QHBoxLayout()
        self.url_entry = QLineEdit()
        self.url_entry.setPlaceholderText(
            "Paste an Apple Music URL and press Add (or Enter)...")
        self.url_entry.returnPressed.connect(self._add_url)
        url_input_row.addWidget(self.url_entry, stretch=1)
        add_btn = QPushButton("Add")
        add_btn.setFixedWidth(60)
        add_btn.clicked.connect(self._add_url)
        url_input_row.addWidget(add_btn)
        url_layout.addLayout(url_input_row)

        self.url_list = QListWidget()
        self.url_list.setSelectionMode(
            QListWidget.SelectionMode.ExtendedSelection)
        self.url_list.setMinimumHeight(60)
        self.url_list.setMaximumHeight(120)
        url_layout.addWidget(self.url_list)

        btn_row = QHBoxLayout()
        rm_btn = QPushButton("Remove Selected")
        rm_btn.clicked.connect(self._remove_selected)
        btn_row.addWidget(rm_btn)
        clr_btn = QPushButton("Clear All")
        clr_btn.clicked.connect(lambda: self.url_list.clear())
        btn_row.addWidget(clr_btn)
        btn_row.addStretch()
        url_layout.addLayout(btn_row)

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

        # ── Colors ──
        color_row1 = QHBoxLayout()
        color_row1.addWidget(QLabel("Text:"))
        self.font_color_btn = QPushButton()
        self.font_color_btn.setFixedSize(28, 28)
        self._font_color = "#FFFFFF"
        self._update_color_btn(self.font_color_btn, self._font_color)
        self.font_color_btn.clicked.connect(
            lambda: self._pick_color("font"))
        color_row1.addWidget(self.font_color_btn)

        color_row1.addWidget(QLabel("Highlight:"))
        self.highlight_color_btn = QPushButton()
        self.highlight_color_btn.setFixedSize(28, 28)
        self._highlight_color = "#FFD400"
        self._update_color_btn(self.highlight_color_btn, self._highlight_color)
        self.highlight_color_btn.clicked.connect(
            lambda: self._pick_color("highlight"))
        color_row1.addWidget(self.highlight_color_btn)
        color_row1.addStretch()
        ql.addLayout(color_row1)

        # Background
        bg_row = QHBoxLayout()
        bg_row.addWidget(QLabel("Background:"))
        self.bg_combo = QComboBox()
        self.bg_combo.addItems([
            "Black", "Green (chroma key)", "Blue (chroma key)",
            "Magenta (chroma key)", "Custom color"])
        self.bg_combo.setToolTip(
            "Black: standard background\n"
            "Green/Blue/Magenta: for chroma key compositing\n"
            "Custom: pick any color")
        self.bg_combo.currentIndexChanged.connect(self._on_bg_changed)
        bg_row.addWidget(self.bg_combo)
        self.bg_color_btn = QPushButton()
        self.bg_color_btn.setFixedSize(28, 28)
        self._bg_color = "#000000"
        self._update_color_btn(self.bg_color_btn, self._bg_color)
        self.bg_color_btn.clicked.connect(
            lambda: self._pick_color("bg"))
        self.bg_color_btn.setEnabled(False)
        bg_row.addWidget(self.bg_color_btn)
        bg_row.addStretch()
        ql.addLayout(bg_row)

        opts.addWidget(quality_group)

        # Audio Separation
        pipe_group = QGroupBox("Audio Separation")
        pl = QVBoxLayout(pipe_group)

        sep_row = QHBoxLayout()
        sep_row.addWidget(QLabel("Model:"))
        self.sep_model_combo = QComboBox()
        self.sep_model_combo.setEditable(True)
        self.sep_model_combo.addItems([
            "model_bs_roformer_ep_317_sdr_12.9755.ckpt",
            "model_bs_roformer_ep_368_sdr_12.9628.ckpt",
            "vocals_mel_band_roformer.ckpt",
            "htdemucs_ft.yaml",
            "htdemucs.yaml",
        ])
        self.sep_model_combo.setCurrentIndex(0)
        self.sep_model_combo.setToolTip(
            "BS-RoFormer 12.97 SDR: best overall quality (default)\n"
            "BS-RoFormer 12.96 SDR: alternative checkpoint\n"
            "MelBand RoFormer: excellent vocals, 12.6 SDR\n"
            "htdemucs_ft: Demucs fine-tuned (legacy, 9.2 SDR)\n"
            "htdemucs: Demucs standard (legacy, 9.0 SDR)\n\n"
            "You can also type any model filename from:\n"
            "  audio-separator --list_models")
        sep_row.addWidget(self.sep_model_combo, stretch=1)
        pl.addLayout(sep_row)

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
        self.edit_lyrics_check = QCheckBox("Edit lyrics before alignment")
        self.edit_lyrics_check.setChecked(True)
        self.edit_lyrics_check.setToolTip(
            "After downloading, pause to review and edit lyrics\n"
            "before alignment and video generation.\n"
            "Useful for fixing incorrect words or removing junk lines.")
        act.addWidget(self.edit_lyrics_check)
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

    def _update_color_btn(self, btn, hex_color):
        btn.setStyleSheet(
            f"background-color: {hex_color}; border: 1px solid #888; "
            f"border-radius: 4px;")

    def _pick_color(self, which):
        from PyQt6.QtWidgets import QColorDialog
        from PyQt6.QtGui import QColor
        if which == "font":
            initial = QColor(self._font_color)
        elif which == "highlight":
            initial = QColor(self._highlight_color)
        else:
            initial = QColor(self._bg_color)
        color = QColorDialog.getColor(initial, self, f"Select {which} color")
        if color.isValid():
            hex_c = color.name()
            if which == "font":
                self._font_color = hex_c
                self._update_color_btn(self.font_color_btn, hex_c)
            elif which == "highlight":
                self._highlight_color = hex_c
                self._update_color_btn(self.highlight_color_btn, hex_c)
            else:
                self._bg_color = hex_c
                self._update_color_btn(self.bg_color_btn, hex_c)

    def _on_bg_changed(self, idx):
        presets = {0: "#000000", 1: "#00FF00", 2: "#0000FF", 3: "#FF00FF"}
        if idx in presets:
            self._bg_color = presets[idx]
            self._update_color_btn(self.bg_color_btn, self._bg_color)
            self.bg_color_btn.setEnabled(False)
        else:
            self.bg_color_btn.setEnabled(True)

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
        # Also accept a URL typed in the entry but not yet added
        pending = self.url_entry.text().strip()
        if pending and "apple.com" in pending:
            self._add_url()

        if self.url_list.count() == 0:
            self.status_label.setText("No URLs added. Paste a URL and click Add.")
            return

        urls = [self.url_list.item(i).text()
                for i in range(self.url_list.count())]

        env_vars = {}
        if self.hsa_check.isChecked():
            env_vars["HSA_OVERRIDE_GFX_VERSION"] = "10.3.0"

        self.log_box.clear()
        self.progress_bar.setValue(0)
        n = len(urls)
        self.status_label.setText(
            f"Processing {n} URL(s) — this may take a while...")
        self._set_running(True)

        self.worker = KaraokeWorker(
            urls=urls,
            output_dir=self.out_entry.text(),
            cookies_path=self.cookie_entry.text(),
            whisper_model=self.model_combo.currentText(),
            language=self.lang_entry.text().strip() or "en",
            mp3_bitrate=self.bitrate_combo.currentText(),
            resolution=self.res_combo.currentText(),
            font_name=self.font_combo.currentText().strip() or "Arial",
            font_color=self._font_color,
            highlight_color=self._highlight_color,
            bg_color=self._bg_color,
            separator_model=self.sep_model_combo.currentText().strip(),
            env_vars=env_vars,
            edit_lyrics=self.edit_lyrics_check.isChecked(),
        )
        self.worker.progress.connect(lambda v: self.progress_bar.setValue(int(v)))
        self.worker.log_output.connect(self._on_log)
        self.worker.finished.connect(self._on_finished)
        self.worker.lyrics_ready.connect(self._on_lyrics_ready)
        self.worker.start()

    def _stop(self):
        if self.worker:
            self.worker.cancel()
            self.status_label.setText("Stopping...")

    def _on_lyrics_ready(self, song_paths):
        """Called when worker pauses for lyrics editing."""
        self.status_label.setText("Edit lyrics and click Continue...")

        songs = [(Path(a), Path(l)) for a, l in song_paths]
        dialog = LyricsEditorDialog(songs, parent=self.window())

        if dialog.exec() == QDialog.DialogCode.Accepted:
            dialog.save_edits()
            self.status_label.setText("Lyrics saved — resuming processing...")
            if self.worker:
                self.worker.resume()
        else:
            # User cancelled from the editor
            if self.worker:
                self.worker.cancel()
            self.status_label.setText("Cancelled.")
            self._set_running(False)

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
