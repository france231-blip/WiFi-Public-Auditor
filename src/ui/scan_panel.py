"""
Pannello di scansione delle reti Wi-Fi.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QHeaderView,
    QGroupBox, QCheckBox, QSpinBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor

from core.scanner import WiFiScanner


class ScanPanel(QWidget):
    """Pannello per la scansione delle reti."""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.scanner = None
        self.scanning = False
        self.mon_interface = None
        
        self.init_ui()

    def init_ui(self):
        """Inizializza gli elementi UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # Controls
        controls = QHBoxLayout()
        
        self.scan_btn = QPushButton('🔍 Avvia Scansione')
        self.scan_btn.setObjectName('btn_success')
        self.scan_btn.clicked.connect(self.toggle_scan)
        self.scan_btn.setEnabled(False)
        controls.addWidget(self.scan_btn)

        controls.addStretch()

        self.ap_count_label = QLabel('AP trovati: 0')
        controls.addWidget(self.ap_count_label)

        layout.addLayout(controls)

        # Tabella AP
        self.ap_table = QTableWidget()
        self.ap_table.setColumnCount(8)
        self.ap_table.setHorizontalHeaderLabels([
            'ESSID', 'BSSID', 'Canale', 'Segnale (dBm)',
            'Criptatura', 'Clienti', 'WPS', 'Info'
        ])
        self.ap_table.setAlternatingRowColors(True)
        self.ap_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.ap_table.setSelectionMode(QTableWidget.SingleSelection)
        self.ap_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.ap_table.horizontalHeader().setStretchLastSection(True)
        self.ap_table.verticalHeader().setVisible(False)
        self.ap_table.setSortingEnabled(True)
        
        layout.addWidget(self.ap_table)

        # Dettagli AP selezionato
        self.detail_label = QLabel('Seleziona un AP per i dettagli')
        self.detail_label.setObjectName('status')
        self.detail_label.setWordWrap(True)
        layout.addWidget(self.detail_label)

    def on_monitor_started(self, mon_interface):
        """Chiamato quando monitor mode viene attivato."""
        self.mon_interface = mon_interface
        self.scan_btn.setEnabled(True)
        self.scanner = WiFiScanner(mon_interface)

    def on_monitor_stopped(self):
        """Chiamato quando monitor mode viene fermato."""
        self.mon_interface = None
        self.scan_btn.setEnabled(False)
        if self.scanning:
            self.stop_scan()

    def toggle_scan(self):
        """Avvia/ferma scansione."""
        if not self.scanning:
            self.start_scan()
        else:
            self.stop_scan()

    def start_scan(self):
        """Avvia la scansione delle reti."""
        if not self.scanner:
            return

        self.scanning = True
        self.scan_btn.setText('⏹ Ferma Scansione')
        self.scan_btn.setObjectName('btn_danger')
        self.main_window.status_label.setText("Scansione in corso...")
        self.ap_table.setRowCount(0)
        
        self.scanner.start_scan(callback=self.update_ap_list)

    def stop_scan(self):
        """Ferma la scansione."""
        if self.scanner:
            self.scanner.stop_scan()
        
        self.scanning = False
        self.scan_btn.setText('🔍 Avvia Scansione')
        self.scan_btn.setObjectName('btn_success')
        self.main_window.status_label.setText("Scansione fermata")

    def update_ap_list(self, aps):
        """Aggiorna la tabella con gli AP trovati."""
        self.ap_table.setSortingEnabled(False)
        self.ap_table.setRowCount(len(aps))
        
        for row, ap in enumerate(aps):
            # ESSID
            item = QTableWidgetItem(ap.essid)
            item.setToolTip(f"Fabricante: {ap.manuf}")
            self.ap_table.setItem(row, 0, item)
            
            # BSSID
            self.ap_table.setItem(row, 1, QTableWidgetItem(ap.bssid))
            
            # Channel
            self.ap_table.setItem(row, 2, QTableWidgetItem(ap.channel))
            
            # Signal
            signal_item = QTableWidgetItem(ap.signal)
            try:
                signal_val = int(ap.signal)
                if signal_val > -50:
                    signal_item.setForeground(QColor('#2ecc71'))
                elif signal_val > -70:
                    signal_item.setForeground(QColor('#f39c12'))
                else:
                    signal_item.setForeground(QColor('#e74c3c'))
            except:
                pass
            self.ap_table.setItem(row, 3, signal_item)
            
            # Encryption
            enc = ap.encryption[:20] + '...' if len(ap.encryption) > 20 else ap.encryption
            self.ap_table.setItem(row, 4, QTableWidgetItem(enc))
            
            # Clients count
            self.ap_table.setItem(row, 5, QTableWidgetItem(str(len(ap.clients))))
            
            # WPS
            wps_status = 'Si' if ap.wps_enabled else ('No' if ap.wps_enabled is False else '?')
            self.ap_table.setItem(row, 6, QTableWidgetItem(wps_status))
            
            # Info
            info = f"Ch{ap.channel} | {ap.encryption}"
            self.ap_table.setItem(row, 7, QTableWidgetItem(info))
        
        self.ap_table.setSortingEnabled(True)
        self.ap_count_label.setText(f'AP trovati: {len(aps)}')

    def get_selected_ap(self):
        """Restituisce l'AP selezionato o None."""
        current_row = self.ap_table.currentRow()
        if current_row < 0:
            return None
        
        bssid = self.ap_table.item(current_row, 1).text()
        if self.scanner:
            for ap in self.scanner.access_points:
                if ap.bssid == bssid:
                    return ap
        return None

    def get_selected_aps(self):
        """Restituisce tutti gli AP selezionati (multi-select)."""
        aps = []
        for index in self.ap_table.selectedIndexes():
            row = index.row()
            bssid = self.ap_table.item(row, 1).text()
            if self.scanner:
                for ap in self.scanner.access_points:
                    if ap.bssid == bssid and ap not in aps:
                        aps.append(ap)
        return aps
