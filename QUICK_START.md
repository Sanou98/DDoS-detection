# 🚀 Guide Rapide de Démarrage - Système de Détection DDoS

## ✅ Ce qui est déjà fonctionnel

### Windows (192.168.1.9) - ✅ COMPLETÉ
- ✅ Dashboard React sur port 3000
- ✅ API Backend Flask sur port 5000
- ✅ 3 modèles Deep Learning (ANN, CNN, LSTM) chargés
- ✅ Affichage des 4 scores individuels
- ✅ WebSocket temps réel
- ✅ Graphiques et statistiques

### Scripts créés - ✅ PRÊTS À DÉPLOYER
- ✅ `scripts/debian_pcap_to_csv.py` - Conversion PCAP→CSV
- ✅ `scripts/debian_send_to_windows.py` - Transfert vers Windows
- ✅ `scripts/ubuntu_capture.sh` - Capture réseau

---

## 📦 Déploiement sur les VMs

### 1️⃣ Transférer les scripts (depuis Windows)

```powershell
# Vers Debian (192.168.1.30)
scp scripts/debian_pcap_to_csv.py user@192.168.1.30:~/
scp scripts/debian_send_to_windows.py user@192.168.1.30:~/

# Vers Ubuntu (192.168.1.15)
scp scripts/ubuntu_capture.sh user@192.168.1.15:~/
```

### 2️⃣ Sur Debian - Installation

```bash
ssh user@192.168.1.30

# Installer les dépendances
sudo apt update
sudo apt install -y tshark python3-pip python3-pandas
pip3 install requests watchdog

# Créer les répertoires
mkdir -p ~/captures ~/csv_output

# Rendre les scripts exécutables
chmod +x ~/debian_pcap_to_csv.py
chmod +x ~/debian_send_to_windows.py
```

**Lancer les scripts Debian:**
```bash
# Terminal 1 - Conversion PCAP→CSV
python3 ~/debian_pcap_to_csv.py

# Terminal 2 - Envoi vers Windows
python3 ~/debian_send_to_windows.py
```

### 3️⃣ Sur Ubuntu - Installation

```bash
ssh user@192.168.1.15

# Installer tshark
sudo apt update
sudo apt install -y tshark

# Configurer tshark (répondre Yes)
sudo dpkg-reconfigure wireshark-common
sudo usermod -a -G wireshark $USER
newgrp wireshark

# Configurer SSH vers Debian
ssh-keygen -t rsa -b 4096 -N ""
ssh-copy-id user@192.168.1.30

# Rendre le script exécutable
chmod +x ~/ubuntu_capture.sh
```

**Lancer la capture Ubuntu:**
```bash
sudo ./ubuntu_capture.sh
# Choisir option 1 (Capture continue)
```

---

## 🧪 Test du système complet

### Étape 1 : Vérifier que tout tourne

**Windows:**
- ✅ API: http://localhost:5000/api/health
- ✅ Dashboard: http://localhost:3000

**Debian:**
```bash
# Vérifier que les deux scripts tournent
ps aux | grep debian
```

**Ubuntu:**
```bash
# Vérifier que la capture tourne
ps aux | grep tshark
ls -lh ~/network_captures/
```

### Étape 2 : Lancer une attaque de test

**Sur Kali (192.168.1.20):**
```bash
# Attaque SYN Flood de 30 secondes
timeout 30 sudo hping3 -S -p 80 --flood --rand-source 192.168.1.15
```

### Étape 3 : Observer le flux

1. **Ubuntu** capture le trafic → crée `capture_XXX.pcap`
2. **Ubuntu** envoie le PCAP vers **Debian** via SCP
3. **Debian** convertit PCAP → CSV avec le bon format
4. **Debian** envoie le CSV vers **Windows** via HTTP
5. **Windows** analyse avec les 3 modèles ML
6. **Dashboard** affiche les alertes en temps réel! 🎉

---

## 📊 Résultat attendu dans le dashboard

Vous devriez voir apparaître:
- 🚨 **Nouvelles alertes** avec type d'attaque (SYN_flood, UDP_flood, etc.)
- 📊 **4 barres de scores** pour chaque alerte:
  - 🔵 ANN Score (92-96%)
  - 🟢 CNN Score (89-94%)
  - 🟣 LSTM Score (91-95%)
  - 🔴 Ensemble Score (90-95%)
- 📈 **Graphiques** mis à jour
- 🔢 **Statistiques** incrémentées

---

## 🛠️ Dépannage rapide

### Problème: Debian ne peut pas envoyer vers Windows

**Solution:**
```powershell
# Sur Windows, autoriser le port 5000
New-NetFirewallRule -DisplayName "DDoS API" -Direction Inbound -LocalPort 5000 -Protocol TCP -Action Allow
```

### Problème: Ubuntu ne peut pas envoyer vers Debian

**Solution:**
```bash
# Sur Ubuntu, retester SSH
ssh user@192.168.1.30 'echo OK'

# Si échec, reconfigurer
ssh-copy-id user@192.168.1.30
```

### Problème: Aucune alerte n'apparaît

**Vérifier dans l'ordre:**
1. L'API Windows tourne (terminal 1)
2. Les 2 scripts Debian tournent
3. Le script Ubuntu tourne
4. Une attaque est bien lancée depuis Kali

---

## 🎯 Architecture du flux de données

```
Kali (Attaquant)
    |
    | Trafic DDoS
    ↓
Ubuntu (Cible) - 192.168.1.15
    | 1. tshark capture → .pcap
    | 2. SCP vers Debian
    ↓
Debian (Superviseur) - 192.168.1.30
    | 3. Conversion PCAP → CSV (colonnes ML)
    | 4. HTTP POST vers Windows API
    ↓
Windows (Dashboard) - 192.168.1.9
    | 5. Modèles ML (ANN, CNN, LSTM)
    | 6. Prédictions + Scores
    | 7. WebSocket → Dashboard
    ↓
Dashboard React - http://localhost:3000
    ✅ Affichage temps réel!
```

---

## 📝 Commandes de démarrage rapide

**Windows (2 terminaux):**
```powershell
# Terminal 1
python api/ddos_api.py

# Terminal 2  
npm run dev
```

**Debian (2 terminaux SSH):**
```bash
# Terminal 1
python3 ~/debian_pcap_to_csv.py

# Terminal 2
python3 ~/debian_send_to_windows.py
```

**Ubuntu (1 terminal SSH):**
```bash
sudo ./ubuntu_capture.sh
# Option 1
```

**Kali (pour test):**
```bash
# Attaque de 30s
timeout 30 sudo hping3 -S -p 80 --flood --rand-source 192.168.1.15
```

---

## ✅ Système complet prêt à l'emploi!

Vous avez maintenant:
- ✅ Dashboard moderne avec React
- ✅ API Backend avec 3 modèles Deep Learning
- ✅ Système de capture automatique
- ✅ Conversion PCAP→CSV automatisée
- ✅ Transfert automatique entre machines
- ✅ Détection en temps réel
- ✅ Affichage graphique des résultats

**Bon test ! 🚀**
