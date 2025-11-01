# Configuration VM Debian (Superviseur) - Adresses IP Réelles

## Adresses IP du système
- **Debian (Superviseur)**: 192.168.223.134
- **Ubuntu (Cible)**: 192.168.1.15  
- **Kali (Attaquant)**: 192.168.223.135
- **Windows (Dashboard)**: 192.168.1.8

## 1. Connexion SSH initiale
```bash
ssh sanou@192.168.223.134
```

## 2. Configuration réseau
```bash
# Créer le script de configuration
nano network_config.sh

# Coller le contenu du script mis à jour, puis :
chmod +x network_config.sh
./network_config.sh debian --hosts --ssh --firewall
```

## 3. Installation des dépendances Python
```bash
# Mettre à jour le système
sudo apt update && sudo apt upgrade -y

# Installer Python et pip
sudo apt install -y python3 python3-pip python3-venv

# Installer les outils réseau
sudo apt install -y wireshark tcpdump nmap net-tools curl wget

# Ajouter l'utilisateur au groupe wireshark
sudo usermod -a -G wireshark $USER

# Configurer les permissions de capture
sudo setcap cap_net_raw,cap_net_admin=eip /usr/bin/tcpdump
sudo setcap cap_net_raw,cap_net_admin=eip /usr/bin/dumpcap
```

## 4. Création de l'environnement Python
```bash
# Créer l'environnement virtuel
python3 -m venv ddos_env
source ddos_env/bin/activate

# Installer les dépendances Python
pip install pandas numpy scapy paramiko scp flask requests python-socketio
```

## 5. Création des répertoires de travail
```bash
mkdir -p ~/ddos_system/{scripts,captures,data_transfer,logs}
cd ~/ddos_system
```

## 6. Script de conversion PCAP vers CSV
```bash
nano scripts/pcap_to_csv.py
```

Contenu du script :
```python
#!/usr/bin/env python3
import pandas as pd
from scapy.all import *
import sys
import os
from datetime import datetime

def extract_features(packet):
    """Extrait les caractéristiques d'un paquet"""
    features = {}
    
    try:
        # Informations IP
        if IP in packet:
            features['src_ip'] = packet[IP].src
            features['dst_ip'] = packet[IP].dst
            features['protocol'] = packet[IP].proto
            features['ip_len'] = packet[IP].len
        else:
            return None
            
        # Informations TCP/UDP
        if TCP in packet:
            features['src_port'] = packet[TCP].sport
            features['dst_port'] = packet[TCP].dport
            features['flags'] = packet[TCP].flags
            features['window'] = packet[TCP].window
        elif UDP in packet:
            features['src_port'] = packet[UDP].sport
            features['dst_port'] = packet[UDP].dport
            features['flags'] = 0
            features['window'] = 0
        else:
            features['src_port'] = 0
            features['dst_port'] = 0
            features['flags'] = 0
            features['window'] = 0
            
        # Métadonnées
        features['timestamp'] = float(packet.time)
        features['packet_len'] = len(packet)
        
        return features
    except:
        return None

def pcap_to_csv(pcap_file, csv_file):
    """Convertit un fichier PCAP en CSV"""
    print(f"Conversion de {pcap_file} vers {csv_file}")
    
    packets = rdpcap(pcap_file)
    features_list = []
    
    for packet in packets:
        features = extract_features(packet)
        if features:
            features_list.append(features)
    
    if features_list:
        df = pd.DataFrame(features_list)
        df.to_csv(csv_file, index=False)
        print(f"✓ {len(features_list)} paquets convertis dans {csv_file}")
        return csv_file
    else:
        print("✗ Aucun paquet valide trouvé")
        return None

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 pcap_to_csv.py <fichier.pcap> <fichier.csv>")
        sys.exit(1)
    
    pcap_file = sys.argv[1]
    csv_file = sys.argv[2]
    
    if not os.path.exists(pcap_file):
        print(f"Erreur: {pcap_file} n'existe pas")
        sys.exit(1)
    
    result = pcap_to_csv(pcap_file, csv_file)
    if result:
        print(f"Conversion terminée: {result}")
```

## 7. Script de transfert de données
```bash
nano scripts/transfer_data.py
```

Contenu :
```python
#!/usr/bin/env python3
import paramiko
from scp import SCPClient
import os
import sys
from datetime import datetime

# Configuration pour Windows
WINDOWS_CONFIG = {
    'hostname': '192.168.1.8',
    'username': 'Sanou',  # Ajustez selon votre utilisateur Windows
    'password': '',  # À configurer
    'remote_path': 'C:\\Users\\Sanou\\Documents\\MEMOIRE_M2\\data\\'
}

def transfer_file(local_file, remote_path=None):
    """Transfère un fichier vers Windows"""
    if not os.path.exists(local_file):
        print(f"Erreur: {local_file} n'existe pas")
        return False
    
    try:
        # Configuration SSH/SCP
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        print(f"Connexion à {WINDOWS_CONFIG['hostname']}...")
        ssh.connect(**WINDOWS_CONFIG)
        
        # Transfert du fichier
        with SCPClient(ssh.get_transport()) as scp:
            remote_file = remote_path or f"{WINDOWS_CONFIG['remote_path']}{os.path.basename(local_file)}"
            print(f"Transfert: {local_file} -> {remote_file}")
            scp.put(local_file, remote_file)
        
        ssh.close()
        print("✓ Transfert terminé")
        return True
        
    except Exception as e:
        print(f"✗ Erreur de transfert: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 transfer_data.py <fichier_local>")
        sys.exit(1)
    
    local_file = sys.argv[1]
    transfer_file(local_file)
```

## 8. Script de surveillance automatique
```bash
nano scripts/auto_monitor.py
```

Contenu :
```python
#!/usr/bin/env python3
import subprocess
import time
import os
import glob
from datetime import datetime

# Configuration
CAPTURE_INTERFACE = "eth0"  # Ajustez selon votre interface
CAPTURE_DIR = "/home/sanou/ddos_system/captures"
DATA_DIR = "/home/sanou/ddos_system/data_transfer"
CAPTURE_DURATION = 60  # secondes

def start_capture():
    """Démarre une capture réseau"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pcap_file = f"{CAPTURE_DIR}/capture_{timestamp}.pcap"
    
    print(f"Démarrage capture: {pcap_file}")
    
    cmd = [
        "tcpdump", 
        "-i", CAPTURE_INTERFACE,
        "-w", pcap_file,
        "-G", str(CAPTURE_DURATION),
        "-W", "1"
    ]
    
    subprocess.run(cmd)
    return pcap_file

def process_capture(pcap_file):
    """Traite une capture PCAP"""
    if not os.path.exists(pcap_file):
        print(f"Erreur: {pcap_file} n'existe pas")
        return
    
    # Conversion PCAP -> CSV
    csv_file = pcap_file.replace('.pcap', '.csv').replace('captures/', 'data_transfer/')
    cmd = ["python3", "scripts/pcap_to_csv.py", pcap_file, csv_file]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"✓ Conversion terminée: {csv_file}")
        
        # Transfert vers Windows
        transfer_cmd = ["python3", "scripts/transfer_data.py", csv_file]
        transfer_result = subprocess.run(transfer_cmd)
        
        if transfer_result.returncode == 0:
            print(f"✓ Transfert terminé: {csv_file}")
        else:
            print(f"✗ Échec transfert: {csv_file}")
    else:
        print(f"✗ Échec conversion: {pcap_file}")

def main():
    """Boucle principale de surveillance"""
    print("Démarrage du système de surveillance automatique")
    print("Appuyez sur Ctrl+C pour arrêter")
    
    try:
        while True:
            # Démarrer une capture
            pcap_file = start_capture()
            
            # Traiter la capture
            process_capture(pcap_file)
            
            # Pause avant la prochaine capture
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\\nArrêt du système de surveillance")

if __name__ == "__main__":
    main()
```

## 9. Test de connectivité
```bash
# Tester la connectivité avec les autres VMs
ping -c 3 192.168.1.15     # Ubuntu
ping -c 3 192.168.223.135  # Kali  
ping -c 3 192.168.1.8      # Windows

# Tester SSH vers les autres VMs (si configuré)
ssh ubuntu@192.168.1.15
ssh kali@192.168.223.135
```

## 10. Démarrage du système
```bash
# Activer l'environnement Python
source ~/ddos_env/bin/activate
cd ~/ddos_system

# Rendre les scripts exécutables
chmod +x scripts/*.py

# Démarrer la surveillance automatique
python3 scripts/auto_monitor.py
```

## Vérifications finales
- [ ] SSH fonctionne
- [ ] Réseau configuré avec les bonnes IPs
- [ ] Python et dépendances installés
- [ ] Scripts créés et exécutables
- [ ] Connectivité testée avec autres VMs
- [ ] Capture réseau fonctionnelle

**Adresse IP finale**: 192.168.223.134