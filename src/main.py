#!/usr/bin/env python3
"""
WiFi-Public-Auditor
Tool per security assessment di reti Wi-Fi pubbliche
Author: Security Researcher
License: MIT (uso educativo e test autorizzati)
"""

import sys
import os
import signal

# Aggiungi src al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from ui.main_window import MainWindow
from ui.resources.style import DARK_STYLE


def signal_handler(sig, frame):
    """Gestisce Ctrl+C pulisce le risorse."""
    print("\n[!] Chiusura in corso...")
    sys.exit(0)


def main():
    signal.signal(signal.SIGINT, signal_handler)
    
    # Deve essere eseguito come root per monitor mode
    if os.geteuid() != 0:
        print("[!] Questo tool richiede privilegi di root.")
        print("[!] Esegui: sudo python3 main.py")
        sys.exit(1)

    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setStyleSheet(DARK_STYLE)
    
    # Permetti selezione testo nella GUI
    app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
