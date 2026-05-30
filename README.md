# WiFi Public Auditor

Tool per security assessment di reti Wi-Fi pubbliche con interfaccia grafica (PyQt5).

> **Attenzione:** Solo per uso educativo e test autorizzati su reti di cui si ha esplicita autorizzazione.

## Funzionalità

- **Scansione reti** con airodump-ng, tabella interattiva con ESSID, BSSID, canale, segnale, crittografia
- **Deauth Attack** per cattura handshake WPA/WPA2
- **PMKID Capture** per reti con WPA3/802.11r
- **WPS Brute Force** con pixie dust (bully/reaver)
- **Evil Twin + Captive Portal** per audit social engineering
- **Report HTML/TXT** automatici

## Installazione

```bash
git clone https://github.com/youruser/WiFi-Public-Auditor.git
cd WiFi-Public-Auditor
chmod +x setup.sh
sudo ./setup.sh
