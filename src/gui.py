"""
Main GUI window for the Whisper Transcriber application.
"""

import os
import sys
from typing import List
from PySide6.QtCore import Qt, QThread
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QTextEdit, QListWidget, QListWidgetItem,
    QLabel, QComboBox, QLineEdit, QCheckBox, QProgressBar, QMessageBox,
    QGroupBox
)

from .worker import TranscribeWorker


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Whisper Transcriber (Offline)")
        self.setMinimumSize(900, 600)
        self.setAcceptDrops(True)

        self.files: List[str] = []
        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        """Initialize the user interface."""
        central = QWidget()
        root = QHBoxLayout(central)

        # Left controls panel
        controls = QVBoxLayout()

        # File controls
        file_box = self.create_file_controls()
        settings_box = self.create_settings_controls()
        
        # Actions
        self.btn_transcribe = QPushButton("Transcribe")
        self.progress = QProgressBar()
        self.progress.setValue(0)

        controls.addWidget(file_box)
        controls.addWidget(settings_box)
        controls.addWidget(self.btn_transcribe)
        controls.addWidget(self.progress)

        # Right panel: log + preview
        right = self.create_right_panel()

        root.addLayout(controls, 1)
        root.addLayout(right, 2)

        self.setCentralWidget(central)

    def create_file_controls(self) -> QGroupBox:
        """Create the file input controls."""
        file_box = QGroupBox("Input Files")
        file_layout = QVBoxLayout()
        
        self.list_widget = QListWidget()
        btn_row = QHBoxLayout()
        self.btn_add = QPushButton("Add Files")
        self.btn_clear = QPushButton("Clear")
        btn_row.addWidget(self.btn_add)
        btn_row.addWidget(self.btn_clear)
        
        file_layout.addWidget(self.list_widget)
        file_layout.addLayout(btn_row)
        file_box.setLayout(file_layout)
        
        return file_box

    def create_settings_controls(self) -> QGroupBox:
        """Create the settings controls."""
        settings_box = QGroupBox("Settings")
        settings_layout = QVBoxLayout()

        # Backend
        backend_row = QHBoxLayout()
        backend_row.addWidget(QLabel("Backend:"))
        self.cmb_backend = QComboBox()
        self.cmb_backend.addItems(["faster-whisper", "openai-whisper"])
        backend_row.addWidget(self.cmb_backend)
        settings_layout.addLayout(backend_row)

        # Model
        model_row = QHBoxLayout()
        model_row.addWidget(QLabel("Model:"))
        self.cmb_model = QComboBox()
        self.cmb_model.addItems(["tiny", "base", "small", "medium", "large-v3"])
        self.cmb_model.setCurrentText("small")
        model_row.addWidget(self.cmb_model)
        settings_layout.addLayout(model_row)

        # Language
        lang_row = QHBoxLayout()
        lang_row.addWidget(QLabel("Language:"))
        self.cmb_lang = QComboBox()
        self.cmb_lang.addItems(["auto", "en", "fr", "de", "es", "it", "pt", "ru", "zh", "ja", "ko"])
        lang_row.addWidget(self.cmb_lang)
        settings_layout.addLayout(lang_row)

        # GPU
        self.chk_gpu = QCheckBox("Use GPU (if available)")
        settings_layout.addWidget(self.chk_gpu)

        # Output dir
        out_row = QHBoxLayout()
        out_row.addWidget(QLabel("Output Folder:"))
        self.txt_outdir = QLineEdit(os.path.join(os.path.expanduser("~"), "WhisperTranscripts"))
        self.btn_browse = QPushButton("Browse")
        out_row.addWidget(self.txt_outdir)
        out_row.addWidget(self.btn_browse)
        settings_layout.addLayout(out_row)

        # Save formats
        self.chk_txt = QCheckBox("Save TXT")
        self.chk_txt.setChecked(True)
        self.chk_srt = QCheckBox("Save SRT")
        self.chk_srt.setChecked(True)
        self.chk_vtt = QCheckBox("Save VTT")

        settings_layout.addWidget(self.chk_txt)
        settings_layout.addWidget(self.chk_srt)
        settings_layout.addWidget(self.chk_vtt)

        settings_box.setLayout(settings_layout)
        return settings_box

    def create_right_panel(self) -> QVBoxLayout:
        """Create the right panel with log and preview."""
        right = QVBoxLayout()
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setPlaceholderText("Logs will appear here...")
        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setPlaceholderText("Transcript preview...")

        right.addWidget(QLabel("Log"))
        right.addWidget(self.log_view, 1)
        right.addWidget(QLabel("Preview (last processed file)"))
        right.addWidget(self.preview, 2)

        return right

    def connect_signals(self):
        """Connect UI signals to their handlers."""
        self.btn_add.clicked.connect(self.add_files_dialog)
        self.btn_clear.clicked.connect(self.clear_files)
        self.btn_browse.clicked.connect(self.choose_outdir)
        self.btn_transcribe.clicked.connect(self.start_transcription)

    # Drag and drop
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        paths = [u.toLocalFile() for u in urls if u.isLocalFile()]
        self.add_files(paths)

    def log(self, msg: str):
        """Add a message to the log view."""
        self.log_view.append(msg)
        self.log_view.verticalScrollBar().setValue(self.log_view.verticalScrollBar().maximum())

    def add_files_dialog(self):
        """Open file dialog to add audio/video files."""
        exts = [
            "Audio/Video (*.wav *.mp3 *.m4a *.flac *.ogg *.aac *.wma *.mp4 *.mov *.mkv *.avi *.webm)",
            "All Files (*)"
        ]
        files, _ = QFileDialog.getOpenFileNames(self, "Select audio/video files", "", ";;".join(exts))
        if files:
            self.add_files(files)

    def add_files(self, files: List[str]):
        """Add files to the processing queue."""
        added = 0
        for p in files:
            if not p or not os.path.isfile(p):
                continue
            if p not in self.files:
                self.files.append(p)
                item = QListWidgetItem(os.path.basename(p))
                item.setToolTip(p)
                self.list_widget.addItem(item)
                added += 1
        if added > 0:
            self.log(f"Added {added} files. Total queued: {len(self.files)}")

    def clear_files(self):
        """Clear the file list."""
        self.files.clear()
        self.list_widget.clear()
        self.log("Cleared file list.")

    def choose_outdir(self):
        """Choose output directory."""
        d = QFileDialog.getExistingDirectory(self, "Choose output folder", self.txt_outdir.text())
        if d:
            self.txt_outdir.setText(d)

    def start_transcription(self):
        """Start the transcription process."""
        if not self.files:
            QMessageBox.warning(self, "No files", "Please add at least one audio/video file.")
            return

        settings = {
            "backend": self.cmb_backend.currentText(),
            "model": self.cmb_model.currentText(),
            "language": self.cmb_lang.currentText(),
            "output_dir": self.txt_outdir.text().strip(),
            "use_gpu": self.chk_gpu.isChecked(),
            "save_txt": self.chk_txt.isChecked(),
            "save_srt": self.chk_srt.isChecked(),
            "save_vtt": self.chk_vtt.isChecked(),
        }

        self.log("Starting transcription... (this may take a while on large models)")
        self.btn_transcribe.setEnabled(False)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)

        self.worker_thread = QThread()
        self.worker = TranscribeWorker(self.files[:], settings)
        self.worker.moveToThread(self.worker_thread)

        # Connect worker signals
        self.worker_thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.status.connect(self.log)
        self.worker.file_done.connect(self.on_file_done)
        self.worker.error.connect(self.on_error)
        self.worker.finished.connect(self.on_finished)

        self.worker_thread.start()

    def on_file_done(self, input_path: str, full_text: str, seg_dicts: list):
        """Handle completion of a single file."""
        self.log(f"Done: {os.path.basename(input_path)}")
        # Show preview of the last processed file
        self.preview.setPlainText(full_text)

    def on_error(self, msg: str):
        """Handle error messages."""
        self.log(f"<span style='color:#b00020'>ERROR:</span> {msg}")

    def on_finished(self):
        """Handle completion of all files."""
        self.log("All tasks finished.")
        self.btn_transcribe.setEnabled(True)
        self.progress.setValue(100)
        # Clean up thread
        self.worker_thread.quit()
        self.worker_thread.wait()


def main():
    """Main entry point for the application."""
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
