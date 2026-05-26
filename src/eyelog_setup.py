import sys
import json
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
CONFIG_FILE = "patient_config.json"
class SetupWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EyeLOG - Настройка пациента")
        self.setFixedSize(600, 500)
        self.setStyleSheet("background-color: #1e1e1e;")
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        title = QLabel("EyeLOG")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: white;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        subtitle = QLabel("Настройка пациента")
        subtitle.setStyleSheet("font-size: 16px; color: #888;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)
        layout.addSpacing(20)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("ФИО пациента")
        self.name_input.setStyleSheet("QLineEdit { background-color: #2a2a2a; border: 1px solid #3a3a3a; border-radius: 10px; padding: 15px; font-size: 16px; color: white; }")
        layout.addWidget(self.name_input)
        self.server_input = QLineEdit()
        self.server_input.setPlaceholderText("IP сервера логов (192.168.1.100:5000)")
        self.server_input.setStyleSheet("QLineEdit { background-color: #2a2a2a; border: 1px solid #3a3a3a; border-radius: 10px; padding: 15px; font-size: 16px; color: white; }")
        layout.addWidget(self.server_input)
        layout.addSpacing(20)
        save_btn = QPushButton("СОХРАНИТЬ И ЗАПУСТИТЬ")
        save_btn.setFixedSize(300, 60)
        save_btn.setStyleSheet("QPushButton { background-color: #2ecc71; border-radius: 12px; font-size: 18px; font-weight: bold; color: white; } QPushButton:hover { background-color: #27ae60; }")
        save_btn.clicked.connect(self.save_and_launch)
        layout.addWidget(save_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #2ecc71; font-size: 14px;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
    def save_and_launch(self):
        name = self.name_input.text().strip()
        server = self.server_input.text().strip()
        if not name or not server:
            self.status_label.setText("Заполните все поля!")
            self.status_label.setStyleSheet("color: #e74c3c; font-size: 14px;")
            return
        config = {"patient_name": name, "server_url": f"http://{server}/log"}
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
app = QApplication(sys.argv)
window = SetupWindow()
window.show()
sys.exit(app.exec())