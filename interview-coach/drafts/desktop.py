
# desktop.py
import sys
import json
import urllib.request
import urllib.error

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QPlainTextEdit, QMessageBox
)

API = "http://127.0.0.1:8765"


def api_request(path, method="GET"):
    req = urllib.request.Request(
        API + path,
        method=method,
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=0.8) as response:
        data = response.read().decode("utf-8")
        return json.loads(data) if data else {}


def find_text(data, keys):
    """Find a useful text field in different backend response shapes."""
    if isinstance(data, dict):
        for key in keys:
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                return value
        for value in data.values():
            found = find_text(value, keys)
            if found:
                return found
    elif isinstance(data, list):
        for item in reversed(data):
            found = find_text(item, keys)
            if found:
                return found
    return ""


class InterviewOverlay(QWidget):
    def __init__(self):
        super().__init__()

        self.expanded = False
        self.listening = False

        self.setWindowTitle("InterviewCopilot AI")
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowCloseButtonHint
        )
        self.setMinimumWidth(340)
        self.setMaximumWidth(480)

        self.build_ui()

        self.poller = QTimer(self)
        self.poller.timeout.connect(self.refresh_state)
        self.poller.start(1200)

        self.collapse()

    def build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 12)
        root.setSpacing(8)

        toolbar = QHBoxLayout()

        self.title = QLabel("● InterviewCopilot")
        self.status = QLabel("Stopped")

        self.toggle_button = QPushButton("Expand")
        self.toggle_button.clicked.connect(self.toggle)

        self.start_button = QPushButton("Start")
        self.start_button.clicked.connect(self.start_audio)

        self.stop_button = QPushButton("Stop")
        self.stop_button.clicked.connect(self.stop_audio)

        toolbar.addWidget(self.title)
        toolbar.addWidget(self.status)
        toolbar.addWidget(self.toggle_button)

        root.addLayout(toolbar)

        controls = QHBoxLayout()
        controls.addWidget(self.start_button)
        controls.addWidget(self.stop_button)
        root.addLayout(controls)

        self.details = QWidget()
        details_layout = QVBoxLayout(self.details)
        details_layout.setContentsMargins(0, 0, 0, 0)

        details_layout.addWidget(QLabel("TRANSCRIPT"))
        self.transcript = QPlainTextEdit()
        self.transcript.setReadOnly(True)
        self.transcript.setMaximumBlockCount(100)
        self.transcript.setMaximumHeight(115)
        details_layout.addWidget(self.transcript)

        details_layout.addWidget(QLabel("SUGGESTED ANSWER"))
        self.answer = QPlainTextEdit()
        self.answer.setReadOnly(True)
        self.answer.setMaximumHeight(190)
        details_layout.addWidget(self.answer)

        copy_button = QPushButton("Copy answer")
        copy_button.clicked.connect(
            lambda: QApplication.clipboard().setText(
                self.answer.toPlainText()
            )
        )
        details_layout.addWidget(copy_button)

        root.addWidget(self.details)

        self.setStyleSheet("""
            QWidget {
                background: #171a22;
                color: #f2f4f8;
                font-family: Segoe UI;
                font-size: 10pt;
            }
            QPushButton {
                background: #30394b;
                color: white;
                border: 0;
                border-radius: 7px;
                padding: 8px 12px;
            }
            QPushButton:hover { background: #45536c; }
            QPlainTextEdit {
                background: #222735;
                color: #f2f4f8;
                border: 1px solid #414b60;
                border-radius: 6px;
                padding: 7px;
            }
        """)

    def collapse(self):
        self.details.hide()
        self.toggle_button.setText("Expand")
        self.expanded = False
        self.resize(360, 88)

    def expand(self):
        self.details.show()
        self.toggle_button.setText("Collapse")
        self.expanded = True
        self.resize(420, 440)

    def toggle(self):
        self.expand() if not self.expanded else self.collapse()

    def start_audio(self):
        try:
            api_request("/audio/start", "POST")
            self.listening = True
            self.status.setText("Listening")
            self.status.setStyleSheet("color: #62d995;")
        except Exception as exc:
            QMessageBox.warning(self, "Audio error", str(exc))

    def stop_audio(self):
        try:
            api_request("/audio/stop", "POST")
        except Exception:
            pass

        self.listening = False
        self.status.setText("Stopped")
        self.status.setStyleSheet("color: #f2f4f8;")

    def refresh_state(self):
        try:
            state = api_request("/state")

            transcript = find_text(
                state, ["transcript", "latest_transcript", "text"]
            )
            answer = find_text(
                state, ["answer", "suggestion", "generated_answer"]
            )

            if transcript:
                self.transcript.setPlainText(transcript)

            if answer:
                self.answer.setPlainText(answer)
                if not self.expanded:
                    self.expand()

            if isinstance(state, dict):
                active = state.get(
                    "listening", state.get("is_listening")
                )
                if active is not None:
                    self.listening = bool(active)
                    self.status.setText(
                        "Listening" if active else "Stopped"
                    )

        except (urllib.error.URLError, TimeoutError, ValueError):
            self.status.setText("Backend offline")

    def closeEvent(self, event):
        self.stop_audio()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = InterviewOverlay()
    window.show()
    sys.exit(app.exec())
