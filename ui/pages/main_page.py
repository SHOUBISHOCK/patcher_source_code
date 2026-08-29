import os
import webbrowser

from PySide6.QtCore import Qt
from services.x64fix import apply_x64_fix
from services.doi_fastdownload import apply_doi_fastdownload_fix
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QTextEdit,
    QPushButton,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QFrame,
)

from ui.cards import make_technical_note_card, make_scrollable, make_warning_card


class MainPage(QWidget):
    def __init__(self, go_blocker, go_home):
        super().__init__()
        self.go_blocker = go_blocker
        self.go_home = go_home
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        title = QLabel("INS2DOI Community Patcher")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #FFD700;")
        layout.addWidget(title)

        subtitle = QLabel("⚠️ Please run as Administrator")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: orange;")
        layout.addWidget(subtitle)

        self.tech_note_card = make_technical_note_card()
        layout.addWidget(make_scrollable(self.tech_note_card), 1)

        actions = QHBoxLayout()
        actions.setSpacing(10)

        self.btn_blocker = QPushButton("Open Server Spam Blocker")
        self.btn_blocker.clicked.connect(self.go_blocker)
        self.btn_blocker.setStyleSheet("background-color:#2c2c2c; color:#ffcc00; height:30px;")
        actions.addWidget(self.btn_blocker, 2)

        self.btn_support = QPushButton("💖 Support Us")
        self.btn_support.clicked.connect(self.show_support)
        self.btn_support.setStyleSheet("background-color:#2c2c2c; color:white; height:30px;")
        actions.addWidget(self.btn_support, 1)

        self.btn_credits = QPushButton("Credits")
        self.btn_credits.clicked.connect(self.show_credits)
        self.btn_credits.setStyleSheet("background-color:#2c2c2c; color:white; height:30px;")
        actions.addWidget(self.btn_credits, 1)

        self.btn_exit = QPushButton("Exit")
        self.btn_exit.clicked.connect(self.close_app)
        self.btn_exit.setStyleSheet("background-color:#2c2c2c; color:white; height:30px;")
        actions.addWidget(self.btn_exit, 1)

        layout.addLayout(actions)

        self.x64_warning = make_warning_card(
            "Close Steam completely before applying a fix below. Steam rewrites its "
            "settings file when it exits, which can silently undo the change if it's "
            "still running."
        )
        layout.addWidget(self.x64_warning)

        self.x64_button = QPushButton("INSURGENCY x64 Fix")
        self.x64_button.clicked.connect(self.handle_x64_fix)
        self.x64_button.setStyleSheet("background-color:#2c2c2c; color:#aaffaa; height:30px;")
        layout.addWidget(self.x64_button)

        self.doi_button = QPushButton("DAY OF INFAMY Fast Download 1GB Tweaked")
        self.doi_button.clicked.connect(self.handle_doi_fix)
        self.doi_button.setStyleSheet("background-color:#2c2c2c; color:#aaffaa; height:30px;")
        layout.addWidget(self.doi_button)

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setMinimumHeight(80)
        self.log_output.setStyleSheet(
            "background-color:#111; color:#ccc; font-family:Consolas; font-size:11px;"
        )
        layout.addWidget(self.log_output)

        self.setLayout(layout)

    def log(self, message):
        self.log_output.append(message)

    def handle_x64_fix(self):
        self.log_output.clear()
        self.log("🚀 Starting X64 fix...\n")
        success = apply_x64_fix(self.log)
        if success:
            self.log("\n🎯 Done.")
        else:
            self.log("\n⚠️ Operation failed.")

    def handle_doi_fix(self):
        self.log_output.clear()
        self.log("🚀 Starting Fast Download 1GB tweak...\n")
        success = apply_doi_fastdownload_fix(self.log)
        if success:
            self.log("\n🎯 Done.")
        else:
            self.log("\n⚠️ Operation failed.")

    def close_app(self):
        os._exit(0)

    def show_credits(self):
        QMessageBox.information(
            self,
            "CREDITS",
            (
                "CREDITS:\n"
                "DeltaMike (contributor)\n"
                "ChrisTX (coder tips)\n"
                "SHOUBI (publishing)\n"
                "OnSync (.bat installers clarification)\n"
                "Rafai (original workaround idea)\n"
                "Bouncy-Henky‼ (spam filter web server)\n"
                "E.G.Cage (all in one patcher coding)\n"
            ),
        )

    def show_support(self):
        webbrowser.open("https://mygamingedge.online/")
