import os
import urllib.request
from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QTextEdit, QProgressBar, QLabel
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QTextCursor, QPixmap
from ui.cards import make_synopsis_section, make_scrollable
from services.firewall import _run_powershell  # ✅ use your silent runner
from services.resource_path import resource_path


class BlockerWorker(QThread):
    progress = Signal(str)
    finished = Signal(bool)

    def run(self):
        try:
            self.progress.emit("[blocker] Starting operation...")
            url = "https://content.hl2dm.org/spamfilter/RogueIPs.txt"

            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            )
            with urllib.request.urlopen(req) as response:
                ips = [line.strip().decode("utf-8") for line in response if line.strip()]

            if not ips:
                self.progress.emit("[blocker] No IPs found in remote list.")
                self.finished.emit(False)
                return

            ip_list = ",".join(ips)
            self.progress.emit(f"[blocker] Loaded {len(ips)} IPs.")

            inbound_name = "INS2DOI_Block_All_IN"
            outbound_name = "INS2DOI_Block_All_OUT"

            # ✅ Remove old rules silently
            _run_powershell(f"Remove-NetFirewallRule -DisplayName '{inbound_name}' -ErrorAction SilentlyContinue")
            _run_powershell(f"Remove-NetFirewallRule -DisplayName '{outbound_name}' -ErrorAction SilentlyContinue")

            # ✅ Add single inbound rule
            _run_powershell(f"""
                New-NetFirewallRule -DisplayName '{inbound_name}' -Direction Inbound -Action Block `
                -RemoteAddress {ip_list} -Profile Any -Protocol Any
            """)

            # ✅ Add single outbound rule
            _run_powershell(f"""
                New-NetFirewallRule -DisplayName '{outbound_name}' -Direction Outbound -Action Block `
                -RemoteAddress {ip_list} -Profile Any -Protocol Any
            """)

            self.progress.emit("[blocker] Operation completed successfully with unified rules.")
            self.finished.emit(True)

        except Exception as e:
            self.progress.emit(f"[blocker] Error: {str(e)}")
            self.finished.emit(False)


class BlockerPage(QWidget):
    def __init__(self, back_cb=None):
        super().__init__()
        self.back_cb = back_cb
        self.worker = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        title = QLabel()
        title.setAlignment(Qt.AlignCenter)
        banner_path = resource_path("assets", "blocker_banner.png")
        title_pixmap = QPixmap(str(banner_path))
        if not title_pixmap.isNull():
            title_pixmap = title_pixmap.scaledToWidth(760, Qt.SmoothTransformation)
            title.setPixmap(title_pixmap)
        else:
            title.setText("Server Spam Blocker")
            title.setStyleSheet("font-size: 18px; font-weight: bold; color: #FFD700;")
        layout.addWidget(title)

        # --- Synopsis dashboard (replaces the old plain-text description box) ---
        self.synopsis_section = make_synopsis_section()
        desc_area = make_scrollable(self.synopsis_section)
        desc_area.setFixedHeight(420)
        layout.addWidget(desc_area)

        self.textbox = QTextEdit()
        self.textbox.setReadOnly(True)
        self.textbox.setStyleSheet(
            "background-color: black; color: #00FFAA; font-family: Consolas; font-size: 11pt;"
        )
        layout.addWidget(self.textbox)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.enable_btn = QPushButton("Enable Blocker")
        self.enable_btn.clicked.connect(self.handle_enable)
        self.enable_btn.setStyleSheet("background-color: #2c2c2c; color: #ffcc00; height: 26px;")
        layout.addWidget(self.enable_btn)

        self.back_btn = QPushButton("Back")
        self.back_btn.clicked.connect(self.back_cb)
        self.back_btn.setStyleSheet("background-color: #2c2c2c; color: white; height: 26px;")
        layout.addWidget(self.back_btn)

        self.setLayout(layout)

    def handle_enable(self):
        self.textbox.clear()
        self.append("[blocker] Starting...")
        self.progress.setValue(10)

        self.worker = BlockerWorker()
        self.worker.progress.connect(self.append)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()

    def append(self, text):
        self.textbox.append(text)
        cursor = self.textbox.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.textbox.setTextCursor(cursor)
        self.textbox.ensureCursorVisible()

    def on_finished(self, success):
        self.progress.setValue(100 if success else 0)
        msg = "[blocker] Done." if success else "[blocker] Failed."
        self.append(msg)
