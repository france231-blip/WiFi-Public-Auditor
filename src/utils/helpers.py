"""
Utility varie.
"""

from datetime import datetime
import subprocess
import re
import os


def get_timestamp():
    """Restituisce timestamp leggibile."""
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def get_manufacturer(bssid):
    """Cerca il vendor dal MAC OUI."""
    oui = bssid[:8].upper().replace(':', '')
    try:
        result = subprocess.run(
            ['grep', '-i', oui, '/usr/share/aircrack-ng/airodump-ng-oui.txt'],
            capture_output=True, text=True, timeout=5
        )
        if result.stdout:
            return result.stdout.strip().split('\t')[-1].strip()
    except:
        pass
    return 'Unknown'


def validate_mac(mac):
    """Valida formato MAC address."""
    pattern = r'^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$'
    return bool(re.match(pattern, mac))


def run_command(cmd, timeout=30):
    """Esegue un comando e restituisce output."""
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout
        )
        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return '', 'Timeout', -1
    except Exception as e:
        return '', str(e), -1
