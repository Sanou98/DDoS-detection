# 🖥️ Guide de Configuration Debian (192.168.1.30)

## ✅ Configuration des IPs
- **Ubuntu (Cible):** 192.168.1.15
- **Debian (Superviseur):** 192.168.1.30
- **Kali (Attaquant):** 192.168.1.20
- **Windows (Dashboard):** 192.168.1.9

---

## 🚀 Étape 1 : Connexion à Debian

```bash
ssh sanou@192.168.1.30
```

---

## 📦 Étape 2 : Installation des dépendances

```bash
# Mise à jour système
sudo apt update && sudo apt upgrade -y

# Installation des outils de capture
sudo apt install -y tcpdump tshark wireshark python3-pip python3-venv

# Ajouter l'utilisateur au groupe wireshark
sudo usermod -a -G wireshark $USER

# IMPORTANT : Redémarrer la session
sudo reboot
```

*Reconnectez-vous après le redémarrage*

---

## 🐍 Étape 3 : Configuration environnement Python

```bash
# Se connecter après redémarrage
ssh sanou@192.168.1.30

# Vérifier les dossiers
cd ~/ddos-supervisor
ls -la

# Créer l'environnement virtuel
python3 -m venv venv

# Activer l'environnement
source venv/bin/activate

# Installer les dépendances Python
pip install pandas requests
```

---

## 🔍 Étape 4 : Déterminer l'interface réseau

```bash
# Lister toutes les interfaces
ip link show

# OU
ifconfig
```

**Notez le nom de votre interface** (ex: `ens33`, `eth0`, `enp0s3`)

Si ce n'est pas `ens33`, modifiez le fichier :

```bash
nano ~/ddos-supervisor/debian_supervisor.py

# Modifier la ligne 29:
# 'capture_interface': 'VOTRE_INTERFACE',  # Remplacer par votre interface
```

---

## ✅ Étape 5 : Test de configuration

```bash
cd ~/ddos-supervisor
source venv/bin/activate

# Mode test (vérifier connectivité et interface)
python3 debian_supervisor.py --mode test
```

**Résultat attendu :**
```
✅ Ubuntu (Cible) (192.168.1.15): OK
✅ Kali (Attaquant) (192.168.1.20): OK
✅ Windows (Dashboard) (192.168.1.9): OK
✅ Interface ens33: OK
✅ Configuration OK - Prêt pour la surveillance
```

---

## 📸 Étape 6 : Test de capture (30 secondes)

```bash
# Capture de 30 secondes (sans sudo si dans groupe wireshark)
python3 debian_supervisor.py --mode capture --duration 30

# OU avec sudo si nécessaire
sudo python3 debian_supervisor.py --mode capture --duration 30
```

**Ce qui va se passer :**
1. 🎯 Capture du trafic réseau (30s)
2. 🔄 Conversion PCAP → CSV
3. 📤 Envoi vers Windows (192.168.1.9)
4. ✅ Notification API Windows

---

## 🔄 Étape 7 : Mode surveillance continue

```bash
# Capture toutes les 2 minutes (120s d'intervalle, 60s de capture)
sudo python3 debian_supervisor.py --mode continuous --interval 120 --duration 60
```

**Pour arrêter :** `Ctrl + C`

---

## 📊 Étape 8 : Vérifier les captures

```bash
# Voir les fichiers PCAP
ls -lh ~/ddos-supervisor/captures/

# Voir les fichiers CSV générés
ls -lh ~/ddos-supervisor/datasets/

# Voir les logs
tail -f ~/ddos-supervisor/supervisor.log
```

---

## 🛠️ Dépannage

### Erreur : "Permission denied" pour tcpdump

```bash
# Ajouter les permissions tcpdump
sudo chmod +x /usr/sbin/tcpdump
sudo setcap cap_net_raw,cap_net_admin=eip /usr/sbin/tcpdump
```

### Erreur : Interface introuvable

```bash
# Lister les interfaces
ip addr show

# Modifier le script avec la bonne interface
nano ~/ddos-supervisor/debian_supervisor.py
```

### Erreur : SCP vers Windows échoue

```bash
# Tester la connexion SSH vers Windows
ssh sanou@192.168.1.9

# Si Windows n'a pas de serveur SSH, installer OpenSSH
# Sur Windows PowerShell (Admin):
# Add-WindowsCapability -Online -Name OpenSSH.Server
# Start-Service sshd
```

---

## 📝 Commandes utiles

```bash
# Voir les processus de capture en cours
ps aux | grep tcpdump

# Tuer une capture bloquée
sudo pkill tcpdump

# Espace disque
df -h

# Nettoyer les anciennes captures
rm ~/ddos-supervisor/captures/*.pcap
rm ~/ddos-supervisor/datasets/*.csv
```

---

## 🎯 Prochaine étape

Une fois Debian configuré et testé, passez à la configuration de **Kali** pour générer les attaques !
