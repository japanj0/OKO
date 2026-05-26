import sys
import json
import os
import socket
import threading
from datetime import datetime
from flask import Flask, request, jsonify
from io import StringIO
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtWebEngineWidgets import QWebEngineView
app = Flask(__name__)
LOG_FILE = "logs.json"
logs = []
def load_logs():
    global logs
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            logs = json.load(f)
def save_logs():
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(logs[-500:], f, indent=2, ensure_ascii=False)
load_logs()
@app.route('/log', methods=['POST'])
def add_log():
    data = request.json
    data["server_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logs.append(data)
    save_logs()
    return jsonify({"status": "ok"})
@app.route('/logs', methods=['GET'])
def get_logs():
    return jsonify(logs[-200:])
@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>EyeLOG - Центр мониторинга</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            html, body { height: 100%; overflow: hidden; }
            body { background: #1e1e1e; color: white; font-family: 'Segoe UI', Arial; display: flex; flex-direction: column; padding: 20px; }
            h1 { color: #2ecc71; margin-bottom: 20px; font-size: 24px; flex-shrink: 0; }
            .filters { margin-bottom: 20px; flex-shrink: 0; display: flex; gap: 10px; align-items: center; justify-content: flex-end; }
            .stats { background: #2a2a2a; padding: 10px 15px; border-radius: 8px; font-size: 14px; color: #888; margin-right: auto; }
            .logs-container { flex: 1; overflow-y: auto; min-height: 0; }
            .log { background: #2a2a2a; margin: 10px 0; padding: 15px; border-radius: 10px; border-left: 4px solid #2ecc71; }
            .time { color: #888; font-size: 12px; }
            .patient { color: #f39c12; font-weight: bold; }
            .action { font-size: 18px; font-weight: bold; color: #2ecc71; margin-top: 5px; }
            .log-count { color: #2ecc71; font-weight: bold; }
        </style>
    </head>
    <body>
        <h1>EyeLOG — Центр мониторинга</h1>
        <div class="filters"><div class="stats" id="stats">Загрузка...</div></div>
        <div class="logs-container" id="logs"></div>
        <script>
            let lastLogsLength = 0;
            async function loadLogs() {
                const res = await fetch('/logs');
                const logsData = await res.json();
                const container = document.getElementById('logs');
                container.innerHTML = logsData.reverse().map(l => `<div class="log"><div class="time">${l.server_time || l.time}</div><div class="patient">${l.patient || "Неизвестно"}</div><div class="action">${l.action}</div></div>`).join('');
                if (logsData.length > lastLogsLength) { container.scrollTop = container.scrollHeight; }
                lastLogsLength = logsData.length;
                const uniquePatients = new Set(logsData.map(l => l.patient).filter(p => p));
                document.getElementById('stats').innerHTML = `Всего записей: <span class="log-count">${logsData.length}</span> | Пациентов: <span class="log-count">${uniquePatients.size}</span>`;
            }
            loadLogs();
            setInterval(loadLogs, 2000);
        </script>
    </body>
    </html>
    '''
def run_flask():
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
class ServerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EyeLOG - Сервер мониторинга")
        self.setGeometry(100, 100, 1400, 800)
        self.setStyleSheet("background-color: #1e1e1e;")
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        left_panel = QWidget()
        left_panel.setFixedWidth(450)
        left_panel.setStyleSheet("background-color: #1a1a2e; border-right: 1px solid #2a2a2a;")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(15, 15, 15, 15)
        title = QLabel("EyeLOG Сервер")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2ecc71; padding: 10px;")
        left_layout.addWidget(title)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet("QTextEdit { background-color: #0d0d1a; color: #00ff00; font-family: 'Consolas', monospace; font-size: 11px; border: none; border-radius: 8px; padding: 10px; }")
        left_layout.addWidget(self.log_text)
        self.ip_label = QLabel("Запуск...")
        self.ip_label.setStyleSheet("color: #888; font-size: 12px; padding: 10px;")
        left_layout.addWidget(self.ip_label)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        self.web_view = QWebEngineView()
        right_layout.addWidget(self.web_view)
        layout.addWidget(left_panel)
        layout.addWidget(right_panel)
        self.flask_thread = threading.Thread(target=run_flask, daemon=True)
        self.flask_thread.start()
        self.redirect_output()
        self.update_ip()
    def redirect_output(self):
        class TextRedirector:
            def __init__(self, text_widget):
                self.text_widget = text_widget
                self.buffer = StringIO()
            def write(self, text):
                self.buffer.write(text)
                if '\n' in text:
                    lines = self.buffer.getvalue()
                    self.text_widget.append(lines)
                    self.buffer = StringIO()
            def flush(self):
                pass
        sys.stdout = TextRedirector(self.log_text)
        sys.stderr = TextRedirector(self.log_text)
    def update_ip(self):
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        self.ip_label.setText(f"Доступно по адресу: http://{local_ip}:5000")
        QTimer.singleShot(3000, lambda: self.web_view.setUrl(QUrl(f"http://{local_ip}:5000")))

app_qt = QApplication(sys.argv)
window = ServerWindow()
window.show()
sys.exit(app_qt.exec())