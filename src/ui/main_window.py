"""
Finestra principale del WiFi-Public-Auditor.
"""

from PyQt5.QtWidgets import (
    QMainWindow, QTabWidget, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QStatusBar,
    QMessageBox, QComboBox, QSplitter, QTextEdit,
    QAction, QMenu, QFileDialog, QApplication
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QIcon

from ui.scan_panel import ScanPanel
from ui.attack_panel import AttackPanel
from ui.report_panel import ReportPanel
from core.interface import InterfaceManager
from utils.helpers import get_timestamp


class MainWindow(QMainWindow):
    """Finestra principale dell'applicazione."""

    def __init__(self):
        super().__init__()
        self.interface_manager = InterfaceManager()
        self.current_interface = None
        self.mon_interface = None
        self.monitor_active = False
        
        self.init_ui()
        self.check_interfaces()

    def init_ui(self):
        """Inizializza l'interfaccia utente."""
        self.setWindowTitle('WiFi Public Auditor v1.0')
        self.setMinimumSize(1200, 800)
        self.setGeometry(100, 100, 1400, 900)

        # Widget centrale
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Header
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel('🔒 WiFi Public Auditor')
        title.setObjectName('title')
        header_layout.addWidget(title)

        header_layout.addStretch()

        # Selezione interfaccia
        header_layout.addWidget(QLabel('Interfaccia:'))
        self.iface_combo = QComboBox()
        self.iface_combo.setMinimumWidth(150)
        self.iface_combo.currentIndexChanged.connect(self.on_interface_changed)
        header_layout.addWidget(self.iface_combo)

        self.refresh_iface_btn = QPushButton('🔄')
        self.refresh_iface_btn.setFixedWidth(40)
        self.refresh_iface_btn.clicked.connect(self.check_interfaces)
        header_layout.addWidget(self.refresh_iface_btn)

        self.mon_btn = QPushButton('▶ Avvia Monitor Mode')
        self.mon_btn.setObjectName('btn_success')
        self.mon_btn.clicked.connect(self.toggle_monitor_mode)
        header_layout.addWidget(self.mon_btn)

        main_layout.addWidget(header)

        # Tabs
        self.tabs = QTabWidget()
        
        self.scan_panel = ScanPanel(self)
        self.attack_panel = AttackPanel(self)
        self.report_panel = ReportPanel(self)
        
        self.tabs.addTab(self.scan_panel, '📡 Scansione')
        self.tabs.addTab(self.attack_panel, '⚡ Attacchi')
        self.tabs.addTab(self.report_panel, '📋 Report')
        
        self.tabs.currentChanged.connect(self.on_tab_changed)
        
        main_layout.addWidget(self.tabs)

        # Status bar
        self.status_bar = QStatusBar()
        self.status_label = QLabel('Pronto - Seleziona un\'interfaccia')
        self.status_label.setObjectName('status')
        self.status_bar.addWidget(self.status_label)
        self.setStatusBar(self.status_bar)

        # Menu bar
        self.create_menu_bar()

    def create_menu_bar(self):
        """Crea la barra dei menu."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('File')
        
        export_action = QAction('Esporta Report...', self)
        export_action.setShortcut('Ctrl+E')
        export_action.triggered.connect(self.export_report)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('Esci', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Tools menu
        tools_menu = menubar.addMenu('Tools')
        
        refresh_action = QAction('Aggiorna Interfacce', self)
        refresh_action.setShortcut('F5')
        refresh_action.triggered.connect(self.check_interfaces)
        tools_menu.addAction(refresh_action)
        
        # Help menu
        help_menu = menubar.addMenu('Help')
        
        about_action = QAction('Info...', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def check_interfaces(self):
        """Controlla le interfacce disponibili."""
        self.interface_manager.refresh()
        self.iface_combo.clear()
        
        interfaces = self.interface_manager.get_interface_names()
        if interfaces:
            self.iface_combo.addItems(interfaces)
            self.status_label.setText(f"Trovate {len(interfaces)} interfacce")
        else:
            self.status_label.setText("⚠ Nessuna interfaccia wireless trovata")

    def on_interface_changed(self, index):
        """Cambia interfaccia selezionata."""
        if index >= 0:
            iface_name = self.iface_combo.currentText()
            for iface in self.interface_manager.interfaces:
                if iface.name == iface_name:
                    self.current_interface = iface
                    break
            self.status_label.setText(f"Interfaccia: {iface_name}")

    def toggle_monitor_mode(self):
        """Attiva/disattiva monitor mode."""
        if not self.current_interface:
            QMessageBox.warning(self, 'Errore', 'Nessuna interfaccia selezionata')
            return

        if not self.monitor_active:
            # Attiva monitor mode
            self.status_label.setText("Attivazione monitor mode...")
            QApplication.processEvents()
            
            try:
                mon_name = self.interface_manager.enable_monitor_mode(
                    self.current_interface.name
                )
                self.mon_interface = mon_name
                self.monitor_active = True
                self.mon_btn.setText('⏹ Ferma Monitor Mode')
                self.mon_btn.setObjectName('btn_danger')
                self.status_label.setText(
                    f"Monitor mode attivo: {mon_name}"
                )
                
                # Aggiorna interfacce disponibili
                self.check_interfaces()
                
                # Notifica i pannelli
                self.scan_panel.on_monitor_started(mon_name)
                self.attack_panel.on_monitor_started(mon_name)
                
            except Exception as e:
                QMessageBox.critical(
                    self, 'Errore',
                    f'Impossibile attivare monitor mode:\n{str(e)}'
                )
                self.status_label.setText("Errore monitor mode")
        else:
            # Disattiva monitor mode
            self.interface_manager.disable_monitor_mode(self.mon_interface)
            self.monitor_active = False
            self.mon_btn.setText('▶ Avvia Monitor Mode')
            self.mon_btn.setObjectName('btn_success')
            self.mon_interface = None
            self.status_label.setText("Monitor mode disattivato")
            
            self.scan_panel.on_monitor_stopped()
            self.attack_panel.on_monitor_stopped()
            self.check_interfaces()

    def on_tab_changed(self, index):
        """Callback cambio tab."""
        if index == 1:  # Attack tab
            self.attack_panel.refresh_targets()

    def export_report(self):
        """Esporta il report corrente."""
        filename, _ = QFileDialog.getSaveFileName(
            self, 'Salva Report',
            'wifi_audit_report.html',
            'HTML Files (*.html);;Text (*.txt)'
        )
        if filename:
            self.report_panel.export_report(filename)

    def show_about(self):
        """Mostra dialog informazioni."""
        QMessageBox.about(
            self, 'WiFi Public Auditor v1.0',
            """<h3>WiFi Public Auditor</h3>
            <p>Tool per security assessment di reti Wi-Fi pubbliche.</p>
            <p><b>Author:</b> Security Researcher</p>
            <p><b>License:</b> MIT</p>
            <p><small>Uso esclusivamente educativo e per test autorizzati.</small></p>
            """
        )

    def closeEvent(self, event):
        """Gestisce la chiusura dell'applicazione."""
        # Ferma eventuali processi in esecuzione
        if hasattr(self, 'attack_panel'):
            self.attack_panel.stop_all()
        if hasattr(self, 'scan_panel'):
            self.scan_panel.stop_scan()
        
        if self.monitor_active and self.mon_interface:
            self.interface_manager.disable_monitor_mode(self.mon_interface)
        
        event.accept()
