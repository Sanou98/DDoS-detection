# Guide de Configuration VMs - DDoS Detection System

## 📋 Adresses IP Finales Confirmées
- **Ubuntu (Cible):** 192.168.1.15
- **Debian (Superviseur):** 192.168.1.30  
- **Kali (Attaquant):** 192.168.1.20
- **Windows (Dashboard):** 192.168.1.9

---

## 1. Configuration VM Ubuntu (Cible) - 192.168.1.15

### Connexion SSH
```bash
ssh sanou@192.168.1.15
```

### Configuration automatique avec script
```bash
# Télécharger le script de configuration mis à jour
wget https://raw.githubusercontent.com/.../network_config_updated.sh
chmod +x network_config_updated.sh

# Exécuter la configuration complète
sudo ./network_config_updated.sh ubuntu --hosts --ssh
```

### Configuration manuelle
```bash
# 1. Mise à jour système
sudo apt update && sudo apt upgrade -y

# 2. Installation Apache
sudo apt install -y apache2
sudo systemctl start apache2
sudo systemctl enable apache2

# 3. Configuration du firewall
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw allow 53        # DNS
sudo ufw --force enable

# 4. Test serveur web
curl http://localhost
```

### Test de connectivité Ubuntu
```bash
# Copier le script de test mis à jour
# puis exécuter:
python3 ubuntu_test_connectivity_updated.py
```

### Services à vérifier sur Ubuntu
```bash
sudo systemctl status apache2
sudo systemctl status ssh
sudo ufw status
```

---

## 2. Configuration VM Debian (Superviseur) - 192.168.1.30

### Connexion SSH
```bash
ssh sanou@192.168.1.30
```

### Configuration automatique
```bash
# Exécuter le script de configuration
sudo ./network_config_updated.sh debian --hosts --ssh
```

### Configuration manuelle Debian
```bash
# 1. Installation des outils de capture
sudo apt update && sudo apt upgrade -y
sudo apt install -y wireshark tshark tcpdump
sudo apt install -y python3 python3-pip python3-venv

# 2. Configuration Wireshark
sudo usermod -a -G wireshark sanou
# Redémarrer la session après cette commande

# 3. Environnement Python pour supervision
mkdir -p /home/sanou/ddos-supervisor/{captures,datasets}
cd /home/sanou/ddos-supervisor

python3 -m venv venv
source venv/bin/activate
pip install pandas scapy psutil requests paramiko scp pyshark

# 4. Copier le script de supervision
# Transférer debian_supervisor_updated.py vers la VM
chmod +x debian_supervisor_updated.py

# 5. Test de configuration
python3 debian_supervisor_updated.py --mode test
```

### Tests Debian
```bash
# Test capture rapide
sudo tcpdump -i ens33 -c 10 host 192.168.1.15

# Test conversion
tshark -r test.pcap -T fields -e ip.src -e ip.dst

# Test connectivité cibles
ping -c 2 192.168.1.15  # Ubuntu
ping -c 2 192.168.1.20  # Kali  
ping -c 2 192.168.1.9   # Windows
```

---

## 3. Configuration VM Kali (Attaquant) - 192.168.1.20

### Connexion SSH
```bash
ssh user@192.168.1.20  # Remplacer 'user' par votre username Kali
```

### Configuration automatique
```bash
sudo ./network_config_updated.sh kali --hosts --ssh
```

### Configuration manuelle Kali
```bash
# 1. Mise à jour Kali
sudo apt update && sudo apt upgrade -y

# 2. Installation outils d'attaque (généralement déjà présents)
sudo apt install -y hping3 nmap masscan
sudo apt install -y python3 python3-pip python3-venv
sudo apt install -y scapy python3-scapy

# 3. Environnement Python pour attaques
mkdir -p /home/user/ddos-attacks  # Adapter le username
cd /home/user/ddos-attacks

python3 -m venv venv
source venv/bin/activate
pip install scapy psutil requests python-dateutil

# 4. Copier les scripts d'attaque
# Transférer kali_attack_scripts_updated.py
chmod +x kali_attack_scripts_updated.py

# 5. Test de configuration
python3 kali_attack_scripts_updated.py --test-connectivity
python3 kali_attack_scripts_updated.py --list-targets
```

### Scripts d'attaque rapides Kali
```bash
# SYN Flood vers Ubuntu
sudo python3 kali_attack_scripts_updated.py --target ubuntu --attack syn --duration 30

# Test ping des cibles
ping -c 2 192.168.1.15  # Ubuntu
ping -c 2 192.168.1.30  # Debian
ping -c 2 192.168.1.9   # Windows
```

---

## 4. Configuration Windows (Dashboard) - 192.168.1.9

### Vérification IP Windows
```powershell
ipconfig
```

### Démarrage du serveur Dashboard
```powershell
cd "C:\Users\Sanou\Documents\MEMOIRE_M2\pratique\DDoS Detection Dashboard"
npm run dev
```

### Test depuis les autres VMs
```bash
# Depuis Ubuntu/Debian/Kali
curl http://192.168.1.9:5000
# ou
wget http://192.168.1.9:5000
```

---

## 5. Tests de Connectivité Globaux

### Matrice de tests à effectuer

| Depuis ↓ Vers → | Ubuntu (.15) | Debian (.30) | Kali (.20) | Windows (.9) |
|------------------|--------------|--------------|------------|--------------|
| **Ubuntu (.15)** | ✅ Local     | ping + SSH   | ping       | ping + API   |
| **Debian (.30)** | ping + SSH   | ✅ Local     | ping + SSH | ping + API   |
| **Kali (.20)**   | ping + SSH   | ping + SSH   | ✅ Local   | ping + API   |
| **Windows (.9)** | SSH Client   | SSH Client   | SSH Client | ✅ Local     |

### Script de test global
Sur chaque VM, exécuter :
```bash
# Test ping vers toutes les autres VMs
for ip in 192.168.1.15 192.168.1.30 192.168.1.20 192.168.1.9; do
    echo -n "Test $ip: "
    if ping -c 1 -W 2 $ip >/dev/null; then
        echo "✅ OK"
    else
        echo "❌ ÉCHEC"
    fi
done
```

### Commandes de diagnostic réseau
```bash
# Voir la table de routage
ip route

# Voir les interfaces réseau
ip addr show

# Voir les connexions actives
netstat -tulnp

# Test DNS
nslookup google.com
```

---

## 6. Workflow de Test Complet

### Étape 1: Démarrage des services
```bash
# Sur Windows
npm run dev  # Dashboard sur port 5000

# Sur Ubuntu  
sudo systemctl start apache2  # Serveur web sur port 80

# Sur Debian
python3 debian_supervisor_updated.py --mode test  # Test configuration

# Sur Kali
python3 kali_attack_scripts_updated.py --test-connectivity  # Test cibles
```

### Étape 2: Test de capture (Debian → Ubuntu)
```bash
# Sur Debian - capture pendant que Ubuntu reçoit du trafic
python3 debian_supervisor_updated.py --mode single --duration 30

# Pendant ce temps, générer du trafic depuis Windows ou Kali:
# Depuis Windows PowerShell:
for ($i=1; $i -le 100; $i++) { 
    Invoke-WebRequest -Uri "http://192.168.1.15" -TimeoutSec 1 -ErrorAction SilentlyContinue
    Start-Sleep -Milliseconds 100
}
```

### Étape 3: Test d'attaque simple (Kali → Ubuntu)
```bash
# Sur Debian - démarrer la surveillance
python3 debian_supervisor_updated.py --mode single --duration 60

# Sur Kali - lancer une attaque légère
sudo python3 kali_attack_scripts_updated.py --target ubuntu --attack syn --duration 30 --threads 5
```

### Étape 4: Vérification pipeline complet
1. **Kali** lance une attaque vers **Ubuntu**
2. **Debian** capture le trafic et le convertit en CSV  
3. **Debian** transfère le CSV vers **Windows**
4. **Windows** analyse avec ML et affiche dans le dashboard

---

## 7. Résolution des Problèmes Courants

### SSH Connection Refused
```bash
# Sur la VM cible
sudo systemctl status ssh
sudo systemctl start ssh
sudo ufw allow 22/tcp
```

### Interface réseau introuvable
```bash
# Lister les interfaces disponibles
ip link show
# Puis modifier dans les scripts: ATTACK_CONFIG['interface'] = 'votre_interface'
```

### Permissions Wireshark
```bash
sudo usermod -a -G wireshark $USER
# Puis se déconnecter/reconnecter ou redémarrer
```

### Scapy privilèges
```bash
# Exécuter les scripts d'attaque avec sudo
sudo python3 kali_attack_scripts_updated.py
```

---

## 8. Commandes de Maintenance

### Arrêt propre de tous les services
```bash
# Sur Kali - arrêter toutes les attaques
sudo pkill -f hping3
sudo pkill -f "python3.*attack"

# Sur Debian - arrêter les captures
sudo pkill -f tcpdump
sudo pkill -f "python3.*supervisor"

# Sur Ubuntu - redémarrer Apache si nécessaire
sudo systemctl restart apache2
```

### Nettoyage des logs et fichiers temporaires
```bash
# Sur Debian
rm -rf /home/sanou/ddos-supervisor/captures/*.pcap
rm -rf /home/sanou/ddos-supervisor/datasets/*.csv

# Sur chaque VM
sudo journalctl --vacuum-time=1d
```

---

## ✅ Checklist de Validation

- [ ] **Toutes les VMs** : Ping vers les 3 autres VMs réussit
- [ ] **Ubuntu** : Apache démarre et répond sur port 80
- [ ] **Debian** : Wireshark/tcpdump capture le trafic vers Ubuntu
- [ ] **Kali** : Scripts d'attaque peuvent cibler Ubuntu
- [ ] **Windows** : Dashboard accessible sur port 5000
- [ ] **Pipeline** : Debian peut transférer CSV vers Windows
- [ ] **SSH** : Connexions SSH fonctionnent entre toutes les VMs Linux

Une fois cette checklist complète, votre environnement est prêt pour les tests de détection DDoS automatisés !

---

*Dernière mise à jour: avec IPs réelles confirmées*
- Ubuntu: 192.168.1.15
- Debian: 192.168.1.30  
- Kali: 192.168.1.20
- Windows: 192.168.1.9