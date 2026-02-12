#!/usr/bin/env python3
"""
Music Toolkit — Demucs Separator + Apple Music Downloader (Gamdl)
A PyQt6 interface combining stem separation and Apple Music downloading.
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


# ─── Main Window ──────────────────────────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Music Toolkit")
        self.setMinimumSize(780, 820)
        self.resize(780, 860)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(6)

        # ── Header ──
        title = QLabel("Music Toolkit")
        title.setObjectName("title")
        layout.addWidget(title)
        subtitle = QLabel("Stem separation  ·  Apple Music downloads  ·  Synced lyrics")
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
        self.tabs.addTab(self.demucs_tab, "🎵  Stem Separator")
        self.tabs.addTab(self.gamdl_tab, "🍎  Apple Music")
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
