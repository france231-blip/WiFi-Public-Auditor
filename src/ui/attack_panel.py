"""
Pannello per gli attacchi alle reti Wi-Fi.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QGroupBox,
    QTextEdit, QComboBox, QSpinBox, QCheckBox,
    QSplitter, QTabWidget, QFormLayout, QLineEdit,
    QProgressBar, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QTextCursor
from PyQt5.QtWidgets import QApplication

from core.deauth import DeauthAttack
from core.pmkid import PMKIDCapture
from core.wps import WPSAttack
from core.evil_twin import EvilTwin
from utils.helpers import get_timestamp


class AttackPanel(QWidget):
    """Pannello per eseguire attacchi."""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.mon_interface = None
        
        # Attack modules
        self.deauth = None
        self.pmkid = None
        self.wps = None
        self.evil_twin = None
        
        self.active_attacks = {}
        
        self.init_ui()

    def init_ui(self):
        """Inizializza UI."""
        layout = QVBoxLayout(self)

        # Attack tabs
        self.attack_tabs = QTabWidget()

        # Tab Deauth
        self.deauth_tab = self._build_deauth_tab()
        self.attack_tabs.addTab(self.deauth_tab, '🎯 Deauth + Handshake')

        # Tab PMKID
        self.pmkid_tab = self._build_pmkid_tab()
        self.attack_tabs.addTab(self.pmkid_tab, '🔑 PMKID Capture')

        # Tab WPS
        self.wps_tab = self._build_wps_tab()
        self.attack_tabs.addTab(self.wps_tab, '📌 WPS Brute')

        # Tab Evil Twin
        self.evil_twin_tab = self._build_evil_twin_tab()
        self.attack_tabs.addTab(self.evil_twin_tab, '👻 Evil Twin')

        layout.addWidget(self.attack_tabs)

        # Log output
        log_group = QGroupBox('Output')
        log_layout = QVBoxLayout()
        
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setMaximumHeight(200)
        log_layout.addWidget(self.log_output)
        
        log_controls = QHBoxLayout()
        self.clear_log_btn = QPushButton('Pulisci Log')
        self.clear_log_btn.clicked.connect(self.log_output.clear)
        log_controls.addWidget(self.clear_log_btn)
        log_controls.addStretch()
        log_layout.addLayout(log_controls)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

    def _build_deauth_tab(self):
        """Costruisce il tab deauth."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # AP target
        target_group = QGroupBox('Target AP')
        target_layout = QFormLayout()
        
        self.deauth_bssid = QLineEdit()
        self.deauth_bssid.setPlaceholderText('AA:BB:CC:DD:EE:FF')
        target_layout.addRow('BSSID:', self.deauth_bssid)
        
        self.deauth_essid = QLineEdit()
        self.deauth_essid.setPlaceholderText('Nome rete')
        target_layout.addRow('ESSID:', self.deauth_essid)
        
        self.deauth_channel = QSpinBox()
        self.deauth_channel.setRange(1, 165)
        self.deauth_channel.setValue(6)
        target_layout.addRow('Canale:', self.deauth_channel)
        
        target_group.setLayout(target_layout)
        layout.addWidget(target_group)

        # Options
        options_group = QGroupBox('Opzioni')
        options_layout = QFormLayout()
        
        self.deauth_client = QLineEdit()
        self.deauth_client.setPlaceholderText('Lascia vuoto per broadcast')
        options_layout.addRow('Client MAC:', self.deauth_client)
        
        self.deauth_packets = QSpinBox()
        self.deauth_packets.setRange(1, 1000)
        self.deauth_packets.setValue(10)
        options_layout.addRow('Pacchetti/ciclo:', self.deauth_packets)
        
        self.deauth_delay = QSpinBox()
        self.deauth_delay.setRange(1, 60)
        self.deauth_delay.setValue(3)
        options_layout.addRow('Delay (s):', self.deauth_delay)
        
        options_group.setLayout(options_layout)
        layout.addWidget(options_group)

        # Controls
        controls = QHBoxLayout()
        
        self.deauth_btn = QPushButton('▶ Avvia Deauth')
        self.deauth_btn.setObjectName('btn_danger')
        self.deauth_btn.clicked.connect(self.start_deauth)
        self.deauth_btn.setEnabled(False)
        controls.addWidget(self.deauth_btn)
        
        self.deauth_stop_btn = QPushButton('⏹ Ferma')
        self.deauth_stop_btn.clicked.connect(self.stop_deauth)
        self.deauth_stop_btn.setEnabled(False)
        controls.addWidget(self.deauth_stop_btn)
        
        self.deauth_status = QLabel('Pronto')
        controls.addWidget(self.deauth_status)
        
        layout.addLayout(controls)
        layout.addStretch()

        return tab

    def _build_pmkid_tab(self):
        """Costruisce il tab PMKID."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        target_group = QGroupBox('Target')
        target_layout = QFormLayout()
        
        self.pmkid_bssid = QLineEdit()
        self.pmkid_bssid.setPlaceholderText('AA:BB:CC:DD:EE:FF (vuoto = tutti)')
        target_layout.addRow('BSSID:', self.pmkid_bssid)
        
        self.pmkid_timeout = QSpinBox()
        self.pmkid_timeout.setRange(10, 600)
        self.pmkid_timeout.setValue(60)
        self.pmkid_timeout.setSuffix(' s')
        target_layout.addRow('Timeout:', self.pmkid_timeout)
        
        target_group.setLayout(target_layout)
        layout.addWidget(target_group)

        controls = QHBoxLayout()
        
        self.pmkid_btn = QPushButton('▶ Avvia Cattura PMKID')
        self.pmkid_btn.setObjectName('btn_danger')
        self.pmkid_btn.clicked.connect(self.start_pmkid)
        self.pmkid_btn.setEnabled(False)
        controls.addWidget(self.pmkid_btn)
        
        self.pmkid_stop_btn = QPushButton('⏹ Ferma')
        self.pmkid_stop_btn.clicked.connect(self.stop_pmkid)
        self.pmkid_stop_btn.setEnabled(False)
        controls.addWidget(self.pmkid_stop_btn)
        
        self.pmkid_status = QLabel('Pronto')
        controls.addWidget(self.pmkid_status)
        
        layout.addLayout(controls)
        layout.addStretch()

        return tab

    def _build_wps_tab(self):
        """Costruisce il tab WPS."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        target_group = QGroupBox('Target')
        target_layout = QFormLayout()
        
        self.wps_bssid = QLineEdit()
        self.wps_bssid.setPlaceholderText('AA:BB:CC:DD:EE:FF')
        target_layout.addRow('BSSID:', self.wps_bssid)
        
        self.wps_essid = QLineEdit()
        self.wps_essid.setPlaceholderText('Nome rete')
        target_layout.addRow('ESSID:', self.wps_essid)
        
        self.wps_channel = QSpinBox()
        self.wps_channel.setRange(1, 165)
        self.wps_channel.setValue(6)
        target_layout.addRow('Canale:', self.wps_channel)
        
        target_group.setLayout(target_layout)
        layout.addWidget(target_group)

        options_group = QGroupBox('Opzioni')
        options_layout = QFormLayout()
        
        self.wps_pixie = QCheckBox('Usa Pixie Dust')
        self.wps_pixie.setChecked(True)
        options_layout.addRow(self.wps_pixie)
        
        options_group.setLayout(options_layout)
        layout.addWidget(options_group)

        controls = QHBoxLayout()
        
        self.wps_btn = QPushButton('▶ Avvia WPS Brute')
        self.wps_btn.setObjectName('btn_danger')
        self.wps_btn.clicked.connect(self.start_wps)
        self.wps_btn.setEnabled(False)
        controls.addWidget(self.wps_btn)
        
        self.wps_stop_btn = QPushButton('⏹ Ferma')
        self.wps_stop_btn.clicked.connect(self.stop_wps)
        self.wps_stop_btn.setEnabled(False)
        controls.addWidget(self.wps_stop_btn)
        
        self.wps_status = QLabel('Pronto')
        controls.addWidget(self.wps_status)
        
        layout.addLayout(controls)
        layout.addStretch()

        return tab

    def _build_evil_twin_tab(self):
        """Costruisce il tab Evil Twin."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        target_group = QGroupBox('Clone Target')
        target_layout = QFormLayout()
        
        self.et_essid = QLineEdit()
        self.et_essid.setPlaceholderText('Nome rete da clonare')
        target_layout.addRow('ESSID:', self.et_essid)
        
        self.et_bssid = QLineEdit()
        self.et_bssid.setPlaceholderText('AA:BB:CC:DD:EE:FF')
        target_layout.addRow('BSSID:', self.et_bssid)
        
        self.et_channel = QSpinBox()
        self.et_channel.setRange(1, 165)
        self.et_channel.setValue(6)
        target_layout.addRow('Canale:', self.et_channel)
        
        target_group.setLayout(target_layout)
        layout.addWidget(target_group)

        self.et_creds_display = QTextEdit()
        self.et_creds_display.setReadOnly(True)
        self.et_creds_display.setPlaceholderText('Credenziali catturate appariranno qui...')
        self.et_creds_display.setMaximumHeight(120)
        layout.addWidget(self.et_creds_display)

        controls = QHBoxLayout()
        
        self.et_btn = QPushButton('▶ Avvia Evil Twin')
        self.et_btn.setObjectName('btn_danger')
        self.et_btn.clicked.connect(self.start_evil_twin)
        self.et_btn.setEnabled(False)
        controls.addWidget(self.et_btn)
        
        self.et_stop_btn = QPushButton('⏹ Ferma')
        self.et_stop_btn.clicked.connect(self.stop_evil_twin)
        self.et_stop_btn.setEnabled(False)
        controls.addWidget(self.et_stop_btn)
        
        self.et_status = QLabel('Pronto')
        controls.addWidget(self.et_status)
        
        layout.addLayout(controls)
        layout.addStretch()

        return tab

    def on_monitor_started(self, mon_interface):
        """Chiamato quando monitor mode viene attivato."""
        self.mon_interface = mon_interface
        self.deauth_btn.setEnabled(True)
        self.pmkid_btn.setEnabled(True)
        self.wps_btn.setEnabled(True)
        self.et_btn.setEnabled(True)

    def on_monitor_stopped(self):
        """Chiamato quando monitor mode viene fermato."""
        self.stop_all()
        self.mon_interface = None

    def refresh_targets(self):
        """Aggiorna i campi target con l'AP selezionato."""
        ap = self.main_window.scan_panel.get_selected_ap()
        if ap:
            self.deauth_bssid.setText(ap.bssid)
            self.deauth_essid.setText(ap.essid)
            self.deauth_channel.setValue(int(ap.channel))
            self.wps_bssid.setText(ap.bssid)
            self.wps_essid.setText(ap.essid)
            self.wps_channel.setValue(int(ap.channel))
            self.et_essid.setText(ap.essid)
            self.et_bssid.setText(ap.bssid)
            self.et_channel.setValue(int(ap.channel))

    def log(self, message, level='INFO'):
        """Scrive un messaggio nel log."""
        colors = {
            'INFO': '#888888', 'OK': '#27ae60', 'WARN': '#f39c12',
            'ERROR': '#e74c3c', 'SUCCESS': '#2ecc71', 'CAPTURE': '#9b59b6'
        }
        color = colors.get(level, '#888888')
        ts = get_timestamp()
        html = f'<span style="color:{color}">[{ts}] [{level}] {message}</span><br>'
        self.log_output.moveCursor(QTextCursor.End)
        self.log_output.insertHtml(html)

    def log_callback(self, message):
        """Callback per log da moduli core."""
        self.log(message, 'INFO')
        QApplication.processEvents()

    # === DEAUTH METHODS ===

    def start_deauth(self):
        """Avvia attacco deauth."""
        if not self.mon_interface or not self.deauth_bssid.text():
            QMessageBox.warning(self, 'Errore', 'Inserisci un BSSID valido')
            return
        self.deauth = DeauthAttack(self.mon_interface)
        self.deauth.start_attack(
            self.deauth_bssid.text(),
            str(self.deauth_channel.value()),
            self.deauth_client.text() or None,
            self.deauth_packets.value(),
            self.deauth_delay.value(),
            callback=self.log_callback
        )
        self.deauth_btn.setEnabled(False)
        self.deauth_stop_btn.setEnabled(True)
        self.deauth_status.setText('Attacco deauth in corso...')

    def stop_deauth(self):
        """Ferma attacco deauth."""
        if self.deauth:
            self.deauth.stop_attack()
        self.deauth_btn.setEnabled(True)
        self.deauth_stop_btn.setEnabled(False)
        self.deauth_status.setText('Fermato')

    # === PMKID METHODS ===

    def start_pmkid(self):
        """Avvia cattura PMKID."""
        if not self.mon_interface:
            return
        self.pmkid = PMKIDCapture(self.mon_interface)
        bssid = self.pmkid_bssid.text() or None
        self.pmkid.start_capture(
            target_bssid=bssid,
            timeout=self.pmkid_timeout.value(),
            callback=self.log_callback
        )
        self.pmkid_btn.setEnabled(False)
        self.pmkid_stop_btn.setEnabled(True)
        self.pmkid_status.setText('Cattura PMKID in corso...')

    def stop_pmkid(self):
        """Ferma cattura PMKID."""
        if self.pmkid:
            result = self.pmkid.stop_capture()
            if result:
                self.log(f"Hash PMKID salvato: {result}", 'SUCCESS')
        self.pmkid_btn.setEnabled(True)
        self.pmkid_stop_btn.setEnabled(False)
        self.pmkid_status.setText('Fermato')

    # === WPS METHODS ===

    def start_wps(self):
        """Avvia attacco WPS."""
        if not self.mon_interface or not self.wps_bssid.text():
            QMessageBox.warning(self, 'Errore', 'Inserisci un BSSID valido')
            return
        self.wps = WPSAttack(self.mon_interface)
        self.wps.start_bruteforce(
            self.wps_bssid.text(),
            str(self.wps_channel.value()),
            self.wps_essid.text(),
            use_pixie=self.wps_pixie.isChecked(),
            callback=self.log_callback
        )
        self.wps_btn.setEnabled(False)
        self.wps_stop_btn.setEnabled(True)
        self.wps_status.setText('WPS brute in corso...')

    def stop_wps(self):
        """Ferma attacco WPS."""
        if self.wps:
            self.wps.stop_attack()
        self.wps_btn.setEnabled(True)
        self.wps_stop_btn.setEnabled(False)
        self.wps_status.setText('Fermato')

    # === EVIL TWIN METHODS ===

    def start_evil_twin(self):
        """Avvia Evil Twin attack."""
        if not self.mon_interface or not self.et_essid.text():
            QMessageBox.warning(self, 'Errore', 'Inserisci un ESSID valido')
            return
        self.evil_twin = EvilTwin(self.mon_interface)
        self.evil_twin.start_attack(
            self.et_essid.text(),
            self.et_bssid.text(),
            str(self.et_channel.value()),
            callback=self.log_callback
        )
        self.et_btn.setEnabled(False)
        self.et_stop_btn.setEnabled(True)
        self.et_status.setText('Evil Twin attivo...')

        # Timer per aggiornare credenziali
        self.et_timer = QTimer()
        self.et_timer.timeout.connect(self._update_et_creds)
        self.et_timer.start(2000)

    def _update_et_creds(self):
        """Aggiorna la lista delle credenziali catturate."""
        if self.evil_twin:
            creds = self.evil_twin.get_credentials()
            if creds:
                self.et_creds_display.setPlainText('\n'.join(creds))

    def stop_evil_twin(self):
        """Ferma Evil Twin."""
        if hasattr(self, 'et_timer') and self.et_timer:
            self.et_timer.stop()
        if self.evil_twin:
            self.evil_twin.stop_attack()
        self.et_btn.setEnabled(True)
        self.et_stop_btn.setEnabled(False)
        self.et_status.setText('Fermato')

    def stop_all(self):
        """Ferma tutti gli attacchi attivi."""
        self.stop_deauth()
        self.stop_pmkid()
        self.stop_wps()
        self.stop_evil_twin()
