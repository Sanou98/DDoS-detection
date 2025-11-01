# Configuration VM Debian (Superviseur)

## 🖥️ Informations VM
- **Rôle** : Superviseur réseau - Capture PCAP et conversion CSV
- **IP suggérée** : 192.168.1.30
- **Services** : Capture réseau, conversion PCAP→CSV, transfert de données

## 📋 Étapes de Configuration

### 1. Connexion et mise à jour initiale
```bash
# Se connecter à la VM Debian
ssh user@192.168.1.30

# Mise à jour du système
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl wget git vim
```

### 2. Configuration réseau
```bash
# Télécharger le script de configuration réseau
wget -O network_config.sh [URL_DU_SCRIPT]
chmod +x network_config.sh

# Configurer l'IP et les hosts
sudo ./network_config.sh debian --hosts --ssh

# Vérifier la configuration
ip addr show
ping -c 2 8.8.8.8
```

### 3. Installation des dépendances système
```bash
# Outils de capture réseau
sudo apt install -y tcpdump wireshark-common tshark
sudo apt install -y python3 python3-pip python3-venv

# Outils réseau supplémentaires
sudo apt install -y net-tools iptables-persistent
sudo apt install -y cifs-utils smbclient openssh-client

# Donner permissions pour capture réseau
sudo usermod -a -G wireshark $USER
```

### 4. Créer l'environnement de travail
```bash
# Créer les répertoires
sudo mkdir -p /opt/ddos-detection/{scripts,output,logs,models}
sudo chown -R $USER:$USER /opt/ddos-detection
chmod -R 755 /opt/ddos-detection

# Créer répertoires de transfert
mkdir -p /opt/ddos-detection/output/{processed,sent,failed}
```

### 5. Installation des dépendances Python
```bash
# Créer environnement virtuel
cd /opt/ddos-detection
python3 -m venv venv
source venv/bin/activate

# Installer les packages
pip install --upgrade pip
pip install scapy pandas numpy
pip install watchdog paramiko requests schedule
pip install psutil python-dateutil pyshark

# Vérifier l'installation
python3 -c "import scapy, pandas, watchdog, paramiko; print('Toutes les dépendances installées!')"
```

### 6. Transférer et configurer les scripts
```bash
# Depuis votre machine Windows, transférer les scripts
# (Exécuter depuis Windows PowerShell)
scp scripts/pcap_to_csv_converter.py user@192.168.1.30:/opt/ddos-detection/scripts/
scp scripts/data_transfer_system.py user@192.168.1.30:/opt/ddos-detection/scripts/
scp vm_requirements.txt user@192.168.1.30:/opt/ddos-detection/

# Sur Debian, rendre exécutable
chmod +x /opt/ddos-detection/scripts/*.py
```

### 7. Configuration du script de conversion PCAP
```bash
cd /opt/ddos-detection/scripts

# Créer fichier de configuration
cat > conversion_config.json << EOF
{
    "input_directory": "/opt/ddos-detection/output",
    "output_directory": "/opt/ddos-detection/output/processed",
    "file_patterns": ["*.pcap", "*.pcapng"],
    "cleanup_after_processing": false,
    "max_file_age_hours": 24
}
EOF
```

### 8. Configuration du transfert de données
```bash
# Créer configuration transfert
cat > /opt/ddos-detection/scripts/transfer_config.json << EOF
{
    "windows_host": "192.168.1.100",
    "windows_user": "Sanou",
    "windows_password": "VOTRE_MOT_DE_PASSE",
    "source_directory": "/opt/ddos-detection/output/processed",
    "destination_directory": "C:/Users/Sanou/Documents/MEMOIRE_M2/données/incoming",
    "transfer_methods": ["api", "scp"],
    "api_endpoint": "http://192.168.1.100:5000/api/upload",
    "file_patterns": ["*.csv", "*.json"],
    "archive_after_transfer": true,
    "retry_attempts": 3,
    "batch_size": 10
}
EOF

# Note: Remplacez VOTRE_MOT_DE_PASSE par votre vrai mot de passe
```

### 9. Scripts de capture automatique
```bash
# Le script auto_capture.sh sera créé par vm_setup_scripts.sh
# Vérifier qu'il existe et le tester
ls -la /opt/ddos-detection/scripts/auto_capture.sh

# Test de capture (30 secondes)
sudo /opt/ddos-detection/scripts/auto_capture.sh eth0 30
```

### 10. Configuration du service systemd
```bash
# Créer le service de monitoring
sudo tee /etc/systemd/system/ddos-monitor.service << EOF
[Unit]
Description=DDoS Detection Continuous Monitoring
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/ddos-detection
ExecStart=/opt/ddos-detection/scripts/continuous_monitoring.sh eth0 60
Restart=always
RestartSec=10
Environment=PYTHONPATH=/opt/ddos-detection/venv/lib/python3.*/site-packages

[Install]
WantedBy=multi-user.target
EOF

# Activer le service (mais ne pas encore démarrer)
sudo systemctl daemon-reload
sudo systemctl enable ddos-monitor
```

### 11. Configuration des permissions de capture
```bash
# Permettre capture sans sudo pour l'utilisateur
sudo setcap cap_net_raw,cap_net_admin=eip /usr/bin/tcpdump

# Créer groupe pcap et ajouter l'utilisateur
sudo groupadd pcap 2>/dev/null || true
sudo usermod -a -G pcap $USER

# Se déconnecter et reconnecter pour appliquer les groupes
exit
ssh user@192.168.1.30
```

### 12. Tests de fonctionnement
```bash
# Test capture réseau
cd /opt/ddos-detection
source venv/bin/activate

# Test conversion PCAP→CSV
python3 scripts/pcap_to_csv_converter.py --help

# Test transfert de données
python3 scripts/data_transfer_system.py --mode scan

# Test capture
sudo tcpdump -i eth0 -c 10 -w /tmp/test.pcap
python3 scripts/pcap_to_csv_converter.py --single-file /tmp/test.pcap --output-dir /tmp
```

### 13. Configuration finale
```bash
# Créer logs rotatifs
sudo tee /etc/logrotate.d/ddos-detection << EOF
/opt/ddos-detection/logs/*.log {
    weekly
    rotate 4
    compress
    delaycompress
    create 644 $USER $USER
}
EOF

# Configurer le firewall (si nécessaire)
sudo ufw allow 22/tcp  # SSH
sudo ufw allow from 192.168.1.0/24  # Réseau local
```

## ✅ Vérification de l'installation

```bash
# Vérifier tous les services
echo "=== Vérification Installation Debian ==="
echo "IP: $(ip route get 8.8.8.8 | grep -oP 'src \K\S+')"
echo "Python: $(python3 --version)"
echo "Tcpdump: $(tcpdump --version 2>&1 | head -1)"

# Vérifier les répertoires
ls -la /opt/ddos-detection/
ls -la /opt/ddos-detection/scripts/

# Vérifier les permissions
groups
id

echo "✅ Configuration Debian terminée!"
```

## 🔧 Commandes utiles

### Démarrage des services
```bash
# Démarrer capture continue
sudo systemctl start ddos-monitor

# Démarrer transfert en temps réel
cd /opt/ddos-detection && source venv/bin/activate
python3 scripts/data_transfer_system.py --mode watcher &
```

### Monitoring
```bash
# Voir les logs de capture
tail -f /opt/ddos-detection/logs/capture.log

# Voir les logs de conversion
tail -f /opt/ddos-detection/logs/conversion.log

# Voir l'état du service
sudo systemctl status ddos-monitor
```

### Dépannage
```bash
# Vérifier connectivité réseau
ping -c 2 192.168.1.100  # Windows
ping -c 2 192.168.1.10   # Ubuntu
ping -c 2 192.168.1.20   # Kali

# Tester capture manuelle
sudo tcpdump -i eth0 -c 5

# Vérifier processus
ps aux | grep -E "(tcpdump|python3)"
```

---
**🎯 La VM Debian est maintenant prête pour la capture et conversion de trafic réseau!**