#!/bin/bash
# setup.sh - Installa dipendenze e prepara l'ambiente

echo "[*] WiFi-Public-Auditor - Setup"

# Verifica che sia Kali Linux
if [ ! -f /etc/debian_version ]; then
    echo "[!] Questo tool è ottimizzato per Kali Linux."
fi

# Installa dipendenze di sistema
echo "[*] Installazione dipendenze di sistema..."
sudo apt-get update
sudo apt-get install -y python3-pip python3-pyqt5 aircrack-ng \
    hcxtools hcxdumptool reaver bully mdk4 hostapd dnsmasq \
    xterm iptables-persistent

# Installa dipendenze Python
echo "[*] Installazione dipendenze Python..."
pip3 install -r requirements.txt

# Crea directory per i report
mkdir -p reports

# Rendi eseguibile main.py
chmod +x src/main.py

echo "[+] Setup completato!"
echo "[*] Esegui: sudo python3 src/main.py"
