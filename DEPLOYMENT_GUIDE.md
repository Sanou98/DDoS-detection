# Guide de Déploiement - Système de Détection DDoS

## Vue d'ensemble

Ce système complet permet la détection automatique d'attaques DDoS en temps réel avec :
- **Kali Linux** : Machine d'attaque pour générer du trafic DDoS
- **Ubuntu** : Machine cible surveillée 
- **Debian** : Superviseur réseau (capture PCAP + conversion CSV)
- **Windows** : Dashboard React + API Backend + Modèle ML

## Architecture du Système

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│    Kali     │───▶│   Ubuntu    │◄───│   Debian    │───▶│   Windows   │
│  (Attaque)  │    │  (Cible)    │    │(Superviseur)│    │(Dashboard)  │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
      │                    │                    │                │
   Génère              Surveille           Capture           Affiche
  Attaques            Performances         & Convertit       Alertes
   DDoS                 Système             PCAP→CSV        Temps Réel
```

---

## 1. Configuration des Machines Virtuelles

### 1.1 Kali Linux (Machine d'Attaque)

```bash
# Se connecter à Kali Linux
ssh user@kali-ip

# Télécharger et exécuter le script de configuration
wget https://raw.githubusercontent.com/.../vm_setup_scripts.sh
chmod +x vm_setup_scripts.sh
sudo ./vm_setup_scripts.sh kali

# Copier le script d'attaque Python
scp kali_attack_scripts.py user@kali-ip:/home/user/
```

**Scripts d'attaque disponibles :**
```bash
# Attaque SYN Flood
sudo python3 /home/user/kali_attack_scripts.py --target 192.168.1.10 --attack syn --duration 120

# Attaque UDP Flood  
sudo python3 /home/user/kali_attack_scripts.py --target 192.168.1.10 --attack udp --port 53 --duration 120

# Attaque mixte (SYN + UDP + ICMP)
sudo python3 /home/user/kali_attack_scripts.py --target 192.168.1.10 --attack mixed --duration 300

# Attaque Slowloris (HTTP)
sudo python3 /home/user/kali_attack_scripts.py --target 192.168.1.10 --attack slowloris --port 80 --connections 500

# Arrêt d'urgence
/home/user/stop_attacks.sh
```

### 1.2 Ubuntu (Machine Cible)

```bash
# Se connecter à Ubuntu
ssh user@ubuntu-ip

# Configuration initiale
sudo ./vm_setup_scripts.sh ubuntu

# Installer les dépendances Python
sudo apt install -y python3-pip python3-psutil python3-requests

# Copier le script de surveillance
scp ubuntu_target_scripts.py user@ubuntu-ip:/home/user/

# Démarrer la surveillance
python3 /home/user/ubuntu_target_scripts.py --action monitor --interval 5
```

**Commandes de surveillance :**
```bash
# Configuration complète
python3 ubuntu_target_scripts.py --action setup

# Surveillance avec simulation de trafic
python3 ubuntu_target_scripts.py --action monitor --duration 300

# Surveillance sans simulation
python3 ubuntu_target_scripts.py --action monitor --no-traffic

# Récupération après attaque
/home/user/recover_after_attack.sh
```

### 1.3 Debian (Superviseur Réseau)

```bash
# Se connecter à Debian  
ssh user@debian-ip

# Configuration du superviseur
sudo ./vm_setup_scripts.sh debian

# Installer les dépendances
sudo pip3 install scapy pandas watchdog paramiko schedule

# Copier les scripts de conversion et transfert
scp pcap_to_csv_converter.py user@debian-ip:/opt/ddos-detection/scripts/
scp data_transfer_system.py user@debian-ip:/opt/ddos-detection/scripts/

# Configuration du transfert de données
cd /opt/ddos-detection/scripts/
python3 data_transfer_system.py --mode scan  # Test initial
```

**Commandes de capture :**
```bash
# Capture manuelle (5 minutes)
/opt/ddos-detection/scripts/auto_capture.sh eth0 300

# Surveillance continue
/opt/ddos-detection/scripts/continuous_monitoring.sh eth0 60

# Service systemd (démarrage automatique)
sudo systemctl start ddos-monitor
sudo systemctl enable ddos-monitor

# Transfert des données
python3 data_transfer_system.py --mode watcher &  # Temps réel
python3 data_transfer_system.py --mode scheduled &  # Programmé
```

---

## 2. Configuration de Windows (Dashboard)

### 2.1 Installation des Dépendances

```powershell
# Naviguer vers le répertoire du projet
cd "C:\Users\Sanou\Documents\MEMOIRE_M2\pratique\DDoS Detection Dashboard"

# Installer Node.js et les dépendances React
npm install

# Installer Python et les dépendances ML
pip install -r requirements.txt

# Si requirements.txt n'existe pas :
pip install flask flask-socketio flask-cors pandas numpy scikit-learn tensorflow keras xgboost scapy
```

### 2.2 Configuration de l'API Backend

```bash
# Démarrer l'API Flask
cd api
python ddos_api.py

# L'API sera accessible sur http://localhost:5000
# WebSocket sur ws://localhost:5000
```

**Endpoints disponibles :**
- `GET /api/stats` - Statistiques générales
- `GET /api/alerts` - Alertes récentes  
- `GET /api/predictions` - Prédictions ML récentes
- `POST /api/upload` - Upload de fichiers CSV depuis Debian
- WebSocket events : `new_alert`, `prediction_update`, `stats_update`

### 2.3 Lancement du Dashboard React

```bash
# Démarrer le serveur de développement
npm run dev

# Ou pour la production
npm run build
npm run preview
```

Le dashboard sera accessible sur `http://localhost:5173`

---

## 3. Orchestration Complète

### 3.1 Utilisation du Script d'Orchestration

```bash
# Démarrer tout le système
python scripts/orchestrator.py --action full-test --duration 300

# Scénarios spécifiques
python scripts/orchestrator.py --action syn-flood --target 192.168.1.10 --duration 120
python scripts/orchestrator.py --action mixed-attack --target 192.168.1.10 --duration 180

# Mode continu
python scripts/orchestrator.py --action continuous --interval 600

# Arrêt d'urgence
python scripts/orchestrator.py --action emergency-stop
```

### 3.2 Configuration Réseau Requise

**Adresses IP suggérées :**
- Kali Linux: `192.168.1.20`
- Ubuntu (cible): `192.168.1.10` 
- Debian (superviseur): `192.168.1.30`
- Windows (dashboard): `192.168.1.100`

**Ports nécessaires :**
- Dashboard React: `5173` (dev) / `3000` (prod)
- API Backend: `5000`
- SSH: `22` (toutes les VMs)
- Apache (Ubuntu): `80`, `443`
- DNS (Ubuntu): `53`

---

## 4. Utilisation du Système

### 4.1 Démarrage Rapide (Mode Test)

1. **Préparer les VMs :**
   ```bash
   # Sur chaque VM
   ./vm_setup_scripts.sh [kali|ubuntu|debian]
   ```

2. **Démarrer Windows :**
   ```bash
   # Terminal 1: API Backend
   cd api && python ddos_api.py
   
   # Terminal 2: Dashboard React
   npm run dev
   ```

3. **Lancer une attaque test :**
   ```bash
   python scripts/orchestrator.py --action syn-flood --target 192.168.1.10 --duration 60
   ```

### 4.2 Mode Production

1. **Surveillance continue Debian :**
   ```bash
   sudo systemctl start ddos-monitor
   python3 data_transfer_system.py --mode watcher &
   ```

2. **Surveillance continue Ubuntu :**
   ```bash
   python3 ubuntu_target_scripts.py --action monitor &
   ```

3. **Dashboard Windows en production :**
   ```bash
   npm run build
   # Déployer avec nginx/apache
   ```

### 4.3 Types d'Attaques Supportées

| Type | Description | Commande |
|------|-------------|----------|
| SYN Flood | Saturation connexions TCP | `--attack syn` |
| UDP Flood | Saturation bande passante UDP | `--attack udp` |
| ICMP Flood | Ping flood | `--attack icmp` |
| Mixed | Combinaison SYN+UDP+ICMP | `--attack mixed` |
| Slowloris | Attaque lente HTTP | `--attack slowloris` |
| DNS Amplification | Amplification DNS | `--attack dns` |

---

## 5. Surveillance et Maintenance

### 5.1 Logs et Diagnostics

**Debian (Capture) :**
```bash
# Logs de capture
tail -f /opt/ddos-detection/logs/capture.log

# Logs de conversion
tail -f /opt/ddos-detection/logs/conversion.log

# Logs de transfert
tail -f /opt/ddos-detection/logs/transfer.log
```

**Ubuntu (Cible) :**
```bash
# Logs de surveillance
tail -f /var/log/ddos-target/monitor_*.log

# Rapports d'attaque
ls /var/log/ddos-target/report_*.json
```

**Windows (Dashboard) :**
```bash
# Logs API Flask
tail -f api/logs/ddos_api.log

# Logs ML
tail -f ml_models/logs/predictions.log
```

### 5.2 Métriques de Performance

Le système collecte automatiquement :
- **Taux de détection** : Précision des prédictions ML
- **Latence** : Temps entre capture et alerte
- **Débit** : Fichiers traités par minute
- **Disponibilité** : Uptime des services

### 5.3 Troubleshooting

**Problème: Pas de transfert Debian → Windows**
```bash
# Vérifier connectivité
ping 192.168.1.100
telnet 192.168.1.100 5000

# Tester transfert manuel
python3 data_transfer_system.py --file /tmp/test.csv
```

**Problème: Dashboard ne reçoit pas d'alertes**
```bash
# Vérifier WebSocket
curl ws://localhost:5000/socket.io/

# Redémarrer API
pkill -f ddos_api.py && python ddos_api.py
```

**Problème: Modèle ML ne fonctionne pas**
```bash
# Vérifier les dépendances
python -c "import tensorflow, sklearn, xgboost"

# Réentraîner le modèle
cd ml_models
python ddos_classifier.py --retrain
```

---

## 6. Sécurité et Bonnes Pratiques

### 6.1 Configuration SSH
```bash
# Générer clés SSH pour l'orchestration
ssh-keygen -t rsa -b 4096 -f ~/.ssh/ddos_system
ssh-copy-id -i ~/.ssh/ddos_system.pub user@vm-ip
```

### 6.2 Isolation Réseau
- Utiliser un réseau isolé pour les tests
- Configurer un VLAN dédié si possible
- Éviter d'exposer les services sur Internet

### 6.3 Sauvegarde
```bash
# Sauvegarder les données importantes
tar -czf backup_$(date +%Y%m%d).tar.gz \
  /opt/ddos-detection/output \
  /var/log/ddos-target \
  ~/Documents/MEMOIRE_M2/données
```

---

## 7. Scripts de Démarrage Automatique

### 7.1 Service Debian (Capture)
```bash
# /etc/systemd/system/ddos-capture.service
[Unit]
Description=DDoS Detection Capture Service
After=network.target

[Service]
Type=simple
User=root
ExecStart=/opt/ddos-detection/scripts/continuous_monitoring.sh eth0 60
Restart=always

[Install]
WantedBy=multi-user.target
```

### 7.2 Service Windows (API)
```batch
# ddos_api_service.bat
@echo off
cd /d "C:\Users\Sanou\Documents\MEMOIRE_M2\pratique\DDoS Detection Dashboard\api"
python ddos_api.py
pause
```

---

## 8. Personnalisation Avancée

### 8.1 Ajout de Nouveaux Types d'Attaques
1. Modifier `kali_attack_scripts.py`
2. Ajouter la méthode d'attaque dans `DDoSAttacker`
3. Mettre à jour l'orchestrateur
4. Réentraîner le modèle ML si nécessaire

### 8.2 Configuration des Seuils d'Alerte
```python
# Dans ddos_classifier.py
ALERT_THRESHOLDS = {
    'critical': 0.9,    # 90% probabilité DDoS
    'high': 0.7,        # 70% probabilité DDoS  
    'medium': 0.5,      # 50% probabilité DDoS
    'low': 0.3          # 30% probabilité DDoS
}
```

### 8.3 Personnalisation Dashboard
```javascript
// src/config/dashboard.js
export const DASHBOARD_CONFIG = {
  refresh_interval: 5000,      // ms
  max_alerts_display: 50,      // nombre
  chart_data_points: 100,      // points
  alert_sound: true            // boolean
}
```

---

## 9. Support et Documentation

- **Logs détaillés** : Consultez les fichiers de log mentionnés
- **Code source** : Commenté et documenté
- **Configuration** : Fichiers JSON modifiables
- **Tests** : Scripts de test automatiques inclus

Pour toute assistance, vérifiez d'abord les logs, puis consultez ce guide de troubleshooting.

---

**🚀 Le système est maintenant prêt à l'utilisation !**