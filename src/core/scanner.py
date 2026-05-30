"""
Scanner per reti Wi-Fi circostanti.
Utilizza airodump-ng per scoprire AP e client.
"""

import subprocess
import re
import threading
import os
import time
import csv
import tempfile


class AccessPoint:
    """Rappresenta un punto di accesso Wi-Fi."""

    def __init__(self, bssid, channel, signal, enc, essid):
        self.bssid = bssid
        self.channel = channel
        self.signal = signal
        self.encryption = enc
        self.essid = essid
        self.clients = []
        self.wps_enabled = None
        self.manuf = ''

    def __str__(self):
        return f"{self.essid:25s} | {self.bssid:17s} | Ch:{self.channel:3s} | {self.signal:3s}dBm | {self.encryption:10s}"


class WiFiScanner:
    """Scanner per reti Wi-Fi."""

    def __init__(self, interface):
        self.interface = interface
        self.process = None
        self.running = False
        self.access_points = []
        self.temp_dir = tempfile.mkdtemp(prefix='wifi_auditor_')
        self.csv_path = os.path.join(self.temp_dir, 'scan')
        self.callback = None

    def start_scan(self, callback=None):
        """
        Avvia la scansione delle reti.
        callback: funzione chiamata con la lista aggiornata di AP.
        """
        self.callback = callback
        self.running = True

        cmd = [
            'airodump-ng',
            self.interface,
            '--write', self.csv_path,
            '--output-format', 'csv',
            '--band', 'abg',
            '--showack'
        ]

        self.process = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        # Thread per il parsing periodico
        thread = threading.Thread(target=self._parse_loop, daemon=True)
        thread.start()

    def stop_scan(self):
        """Ferma la scansione."""
        self.running = False
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except:
                self.process.kill()

    def _parse_loop(self):
        """Legge periodicamente il file CSV e aggiorna la lista."""
        while self.running:
            time.sleep(3)
            self._parse_csv()
            if self.callback:
                self.callback(self.access_points)

    def _parse_csv(self):
        """Estrae gli AP dal file CSV generato da airodump-ng."""
        self.access_points = []
        csv_file = self.csv_path + '-01.csv'

        if not os.path.exists(csv_file):
            return

        try:
            with open(csv_file, 'r', errors='ignore') as f:
                content = f.read()
                
            # Dividi in sezioni AP e client
            sections = content.split('Station MAC,')
            ap_section = sections[0] if sections else ''

            lines = ap_section.strip().split('\n')
            for line in lines:
                if not line.strip() or line.startswith('BSSID') or line.startswith('Station'):
                    continue

                # CSV parsing
                parts = [p.strip() for p in line.split(',')]
                if len(parts) >= 14:
                    bssid = parts[0].strip()
                    if not re.match(r'([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}', bssid):
                        continue

                    channel = parts[3].strip()
                    signal = parts[8].strip()
                    enc = parts[5].strip() if parts[5].strip() else parts[6].strip()
                    essid = parts[13].strip()

                    if not essid or essid == '':
                        essid = '<Hidden SSID>'

                    ap = AccessPoint(bssid, channel, signal, enc, essid)
                    self.access_points.append(ap)

        except Exception as e:
            pass

    def get_ap_list(self):
        """Restituisce la lista corrente di AP."""
        return self.access_points

    def cleanup(self):
        """Rimuove i file temporanei."""
        self.stop_scan()
        try:
            import shutil
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        except:
            pass
