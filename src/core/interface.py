"""
Gestione delle interfacce di rete wireless.
Rilevamento, monitor mode, ecc.
"""

import subprocess
import re
import time
import netifaces


class WirelessInterface:
    """Rappresenta un'interfaccia wireless."""

    def __init__(self, name):
        self.name = name
        self.mon_name = None
        self.is_monitor = False
        self.mac = self._get_mac()

    def _get_mac(self):
        """Recupera il MAC dell'interfaccia."""
        try:
            result = subprocess.run(
                ['iw', 'dev', self.name, 'info'],
                capture_output=True, text=True, timeout=5
            )
            for line in result.stdout.split('\n'):
                if 'addr' in line:
                    return line.split()[-1]
        except:
            pass
        return '00:00:00:00:00:00'

    def __str__(self):
        status = "MON" if self.is_monitor else "MAN"
        return f"{self.name} [{status}] {self.mac}"


class InterfaceManager:
    """Gestisce le interfacce wireless e il monitor mode."""

    def __init__(self):
        self.interfaces = []
        self.refresh()

    def refresh(self):
        """Aggiorna la lista delle interfacce wireless."""
        self.interfaces = []
        try:
            result = subprocess.run(
                ['iwconfig'], capture_output=True, text=True, timeout=5
            )
            for line in result.stdout.split('\n'):
                match = re.match(r'^(\S+)\s+', line)
                if match:
                    iface = match.group(1)
                    if iface != 'lo':
                        self.interfaces.append(WirelessInterface(iface))
        except:
            pass

    def get_interfaces(self):
        """Restituisce le interfacce trovate."""
        return self.interfaces

    def get_interface_names(self):
        """Restituisce i nomi delle interfacce."""
        return [iface.name for iface in self.interfaces]

    def enable_monitor_mode(self, iface_name):
        """
        Abilita il monitor mode su un'interfaccia.
        Restituisce il nome dell'interfaccia in monitor mode.
        """
        # Kill processi che potrebbero interferire
        subprocess.run(['airmon-ng', 'check', 'kill'],
                       capture_output=True, timeout=10)

        result = subprocess.run(
            ['airmon-ng', 'start', iface_name],
            capture_output=True, text=True, timeout=15
        )

        # Ricava il nome dell'interfaccia monitor
        mon_name = iface_name + 'mon'
        # A volte airmon-ng usa nomi diversi
        for line in result.stdout.split('\n'):
            if 'monitor mode' in line.lower() or 'mon mode' in line.lower():
                parts = line.split()
                for part in parts:
                    if 'mon' in part and part != 'monitor':
                        mon_name = part
                        break

        time.sleep(1)
        self.refresh()
        return mon_name

    def disable_monitor_mode(self, iface_name):
        """Disabilita il monitor mode."""
        subprocess.run(['airmon-ng', 'stop', iface_name],
                       capture_output=True, timeout=10)
        subprocess.run(['systemctl', 'restart', 'NetworkManager'],
                       capture_output=True, timeout=10)
        self.refresh()

    def check_supported_freq(self, iface_name):
        """Controlla se l'interfaccia supporta 5GHz."""
        try:
            result = subprocess.run(
                ['iw', 'list'], capture_output=True, text=True, timeout=5
            )
            return '5180 MHz' in result.stdout
        except:
            return False
