DARK_STYLE = """
QMainWindow {
    background-color: #0f172a;
}

QWidget {
    color: #f8fafc;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}

QLabel {
    font-weight: 500;
}

QProgressBar {
    border: 1px solid #334155;
    border-radius: 6px;
    background-color: #1e293b;
    text-align: center;
    color: #ffffff;
    font-weight: bold;
}

QProgressBar::chunk {
    background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, 
                        stop:0 #2563eb, stop:1 #3b82f6);
    border-radius: 5px;
}

QPushButton {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #334155;
    border-color: #475569;
}

QPushButton:pressed {
    background-color: #0f172a;
}

QPushButton#start_btn {
    background-color: #16a34a;
    border: 1px solid #15803d;
}

QPushButton#start_btn:hover {
    background-color: #15803d;
}

QPushButton#stop_btn {
    background-color: #dc2626;
    border: 1px solid #b91c1c;
}

QPushButton#stop_btn:hover {
    background-color: #b91c1c;
}

QPushButton:disabled {
    background-color: #1e293b;
    color: #64748b;
    border-color: #1e293b;
}

QTextEdit {
    background-color: #020617;
    border: 1px solid #334155;
    border-radius: 6px;
    font-family: 'Consolas', monospace;
    padding: 8px;
    color: #38bdf8;
}
"""