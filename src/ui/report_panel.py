"""
Pannello per la generazione dei report.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTextEdit, QLabel, QGroupBox, QFileDialog,
                             QCheckBox, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QTextCursor
from utils.helpers import get_timestamp


class ReportPanel(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.report_data = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        controls = QHBoxLayout()
        self.export_html_btn = QPushButton('📄 Esporta HTML')
        self.export_html_btn.clicked.connect(lambda: self.export_report('html'))
        controls.addWidget(self.export_html_btn)

        self.export_txt_btn = QPushButton('📝 Esporta TXT')
        self.export_txt_btn.clicked.connect(lambda: self.export_report('txt'))
        controls.addWidget(self.export_txt_btn)

        self.clear_btn = QPushButton('Pulisci')
        self.clear_btn.clicked.connect(self.clear_report)
        controls.addWidget(self.clear_btn)
        controls.addStretch()

        layout.addLayout(controls)

        self.report_text = QTextEdit()
        self.report_text.setReadOnly(True)
        layout.addWidget(self.report_text)

    def add_entry(self, entry_type, data):
        ts = get_timestamp()
        self.report_data.append({'type': entry_type, 'data': data, 'timestamp': ts})
        html = f'<b>[{ts}]</b> <span style="color:#0d7377">{entry_type}:</span> {data}<br>'
        self.report_text.moveCursor(QTextCursor.End)
        self.report_text.insertHtml(html)

    def export_report(self, fmt='html'):
        if fmt == 'html':
            filename, _ = QFileDialog.getSaveFileName(
                self, 'Salva Report', 'wifi_audit_report.html', 'HTML (*.html)')
            if filename:
                self._export_html(filename)
        else:
            filename, _ = QFileDialog.getSaveFileName(
                self, 'Salva Report', 'wifi_audit_report.txt', 'TXT (*.txt)')
            if filename:
                self._export_txt(filename)

    def _export_html(self, filename):
        html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8">
<title>WiFi Public Audit Report</title>
<style>
body {{ font-family: monospace; background:#1e1e1e; color:#d4d4d4; padding:20px; }}
h1 {{ color:#0d7377; }}
.entry {{ border-left:3px solid #0d7377; padding:5px; margin:5px 0; }}
.timestamp {{ color:#888; }}
</style></head><body>
<h1>🔒 WiFi Public Audit Report</h1>
<p>Generated: {get_timestamp()}</p>
<hr>"""
        for entry in self.report_data:
            html += f'<div class="entry"><span class="timestamp">[{entry["timestamp"]}]</span> <b>{entry["type"]}:</b> {entry["data"]}</div>'
        html += '</body></html>'
        with open(filename, 'w') as f:
            f.write(html)
        QMessageBox.information(self, 'OK', f'Report salvato: {filename}')

    def _export_txt(self, filename):
        with open(filename, 'w') as f:
            f.write("=== WiFi Public Audit Report ===\n")
            f.write(f"Data: {get_timestamp()}\n")
            f.write("=" * 40 + "\n\n")
            for entry in self.report_data:
                f.write(f"[{entry['timestamp']}] {entry['type']}: {entry['data']}\n")
        QMessageBox.information(self, 'OK', f'Report salvato: {filename}')

    def clear_report(self):
        self.report_data.clear()
        self.report_text.clear()
