# 🚀 Guide Complet : Réception → Analyse ML → Affichage Dashboard

## 📋 Vue d'ensemble

Ce guide explique comment les données circulent depuis Debian jusqu'au Dashboard en utilisant les 3 modèles Deep Learning (ANN, CNN, LSTM).

---

## 🎯 Architecture Complète

```
DEBIAN (192.168.1.30)
   ↓ Capture trafic
   ↓ PCAP → CSV
   ↓ SCP vers Windows
   
WINDOWS (192.168.1.9)
   ↓ Dossier: données/incoming/
   ↓ 
API Backend (Port 5000)
   ↓ Watchdog détecte nouveau CSV
   ↓ Charge et préprocess données
   ↓ 
   ├─ ANN (40% poids) ──┐
   ├─ CNN (30% poids) ──┼─→ Ensemble Prediction
   └─ LSTM (30% poids) ─┘
   ↓
   ↓ WebSocket
   ↓
Dashboard React (Port 3000)
   └─ Affichage temps réel
```

---

## ✅ **ÉTAPE 1 : Vérifier que les modèles sont entraînés**

### Vérifier si l'entraînement est terminé

L'entraînement est en cours dans la fenêtre PowerShell. Attendez de voir :

```
✅ Modèle ANN sauvegardé
✅ Modèle CNN sauvegardé  
✅ Modèle LSTM sauvegardé
=== RÉSULTATS DE L'ÉVALUATION ===
ANN - Accuracy: 0.XXXX
CNN - Accuracy: 0.XXXX
LSTM - Accuracy: 0.XXXX
Ensemble (ANN+CNN+LSTM) - Accuracy: 0.XXXX
```

### Vérifier que les fichiers modèles existent

```powershell
ls ml_models\models\

# Vous devriez voir :
# - ann_model.h5
# - cnn_model.h5
# - lstm_model.h5
# - scaler.pkl
# - metrics.json
```

---

## ✅ **ÉTAPE 2 : Démarrer l'API Backend**

### Dans un nouveau terminal PowerShell

```powershell
cd "C:\Users\Sanou\Documents\MEMOIRE_M2\pratique\DDoS Detection Dashboard"

.\venv\Scripts\Activate.ps1

python api\ddos_api.py
```

### Ce que vous devriez voir :

```
INFO:__main__:Démarrage de l'API DDoS Detection
INFO:__main__:✅ Modèle ANN chargé
INFO:__main__:✅ Modèle CNN chargé
INFO:__main__:✅ Modèle LSTM chargé
INFO:__main__:✅ Scaler chargé
INFO:__main__:Modèles ML chargés avec succès
INFO:watchdog.observers.inotify_buffer:Surveillance des fichiers activée: C:\...\données\incoming
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.1.9:5000
```

---

## ✅ **ÉTAPE 3 : Démarrer le Dashboard React**

### Dans un autre terminal PowerShell

```powershell
cd "C:\Users\Sanou\Documents\MEMOIRE_M2\pratique\DDoS Detection Dashboard"

npm run dev
```

### Ouvrir dans le navigateur

```
http://localhost:3000
```

Vous devriez voir le dashboard avec :
- 🟢 Statut "Connected" en haut
- Statistiques en temps réel
- Zone d'alertes (vide pour l'instant)

---

## ✅ **ÉTAPE 4 : Tester la réception de données**

### Option A : Test Local (sans Debian)

Dans un nouveau terminal :

```powershell
cd "C:\Users\Sanou\Documents\MEMOIRE_M2\pratique\DDoS Detection Dashboard"

.\venv\Scripts\Activate.ps1

python test_incoming_data.py
```

**Résultat attendu :**
```
============================================================
TEST DE RÉCEPTION ET ANALYSE DES DONNÉES
============================================================

🔍 Test de l'API...
✅ API Status: healthy
✅ Classifier loaded: True

============================================================
🔧 Génération de données de test...
✅ Fichier créé: ..\données\incoming\test_capture_20251022_154530.csv
📊 100 lignes de données
🎯 28 attaques simulées (28.0%)

⏱️  Attente du traitement par l'API (10 secondes)...

============================================================
📡 Surveillance des alertes récentes...
✅ 28 alertes trouvées:
   - 2025-10-22T15:45:35: syn_flood (score: 0.92)
   - 2025-10-22T15:45:35: udp_flood (score: 0.85)
   ...
```

**Sur le Dashboard**, vous verrez :
- ✨ Les alertes s'afficher en temps réel
- 📊 Les statistiques se mettre à jour
- 🎨 Les graphiques se remplir

---

### Option B : Test depuis Debian (Réel)

**Sur Debian (192.168.1.30) :**

```bash
cd ~/ddos-supervisor
source venv/bin/activate

# Lancer une capture de 30 secondes
sudo python3 debian_supervisor.py --mode capture --duration 30
```

**Ce qui se passe :**
1. Debian capture le trafic réseau (30s)
2. Conversion PCAP → CSV
3. Envoi automatique vers Windows via SCP
4. Windows API détecte le fichier
5. Analyse avec ANN, CNN, LSTM
6. Résultats affichés sur Dashboard

---

## 📊 **ÉTAPE 5 : Comprendre les résultats affichés**

### Sur le Dashboard vous verrez :

#### **1. Alertes en temps réel**

```
🚨 Alerte DDoS Détectée
───────────────────────
Type: SYN Flood
Source: 45.123.67.89 (CN)
Destination: 192.168.1.15:80
Confiance: 94.2%

Modèles:
├─ ANN:  0.95 (40% poids) ✅
├─ CNN:  0.92 (30% poids) ✅
└─ LSTM: 0.96 (30% poids) ✅

Score Ensemble: 0.942
Sévérité: CRITIQUE
```

#### **2. Statistiques globales**

```
📊 Statistiques
─────────────────
Flux traités: 2,458
Attaques: 347 (14.1%)
Dernière mise à jour: Il y a 2s
```

#### **3. Graphiques**

- **Timeline des attaques** : Courbe montrant l'évolution dans le temps
- **Types d'attaques** : Camembert (SYN Flood, UDP Flood, ICMP, etc.)
- **Distribution des scores** : Histogramme des confiances du modèle
- **Pays sources** : Carte du monde ou liste

---

## 🔄 **ÉTAPE 6 : Mode Production (Temps Réel Continu)**

### Sur Debian - Surveillance continue

```bash
# Capture toutes les 2 minutes
sudo python3 debian_supervisor.py --mode continuous --interval 120 --duration 60
```

### Sur Windows - Gardez actifs :

**Terminal 1 : API Backend**
```powershell
python api\ddos_api.py
```

**Terminal 2 : Dashboard React**
```powershell
npm run dev
```

### Sur Kali - Générer des attaques

```bash
# Attaque SYN Flood
./syn_flood.sh 192.168.1.15 80 60

# Attaque UDP Flood
./udp_flood.sh 192.168.1.15 53 60
```

---

## 🛠️ Dépannage

### L'API ne reçoit pas les fichiers

```powershell
# Vérifier le dossier incoming
ls ..\données\incoming\

# Vérifier les logs API
# Dans le terminal où tourne l'API, cherchez :
# "Traitement du nouveau fichier: ..."
```

### Les modèles ne sont pas chargés

```powershell
# Vérifier les fichiers modèles
ls ml_models\models\

# Si manquants, réentraîner :
python ml_models\ddos_classifier.py --train
```

### Le Dashboard ne reçoit pas les données

Ouvrez la console du navigateur (F12) et cherchez :
```
WebSocket connected ✅
Received new_detection event
```

Si erreur de connexion WebSocket :
- Vérifier que l'API tourne sur port 5000
- Vérifier le CORS dans l'API

---

## 📝 Commandes de Monitoring

### Voir les logs API en temps réel

```powershell
# Si l'API tourne dans un terminal, les logs s'affichent directement
# Sinon, rediriger vers un fichier :
python api\ddos_api.py > api_logs.txt 2>&1
```

### Voir les fichiers traités

```powershell
# Fichiers CSV entrants
ls ..\données\incoming\*.csv | Sort-Object LastWriteTime -Descending | Select-Object -First 10

# Statistiques
Get-ChildItem ..\données\incoming\*.csv | Measure-Object -Property Length -Sum
```

---

## 🎯 Workflow Complet

### Test de bout en bout

1. **Démarrer l'API** ✅
2. **Démarrer le Dashboard** ✅  
3. **Ouvrir http://localhost:3000** ✅
4. **Générer du trafic** :
   - Option rapide : `python test_incoming_data.py`
   - Option réelle : Capture depuis Debian
5. **Observer les résultats** en temps réel sur le Dashboard

---

## 🎉 Félicitations !

Vous avez maintenant un système complet de détection DDoS en temps réel utilisant 3 modèles Deep Learning (ANN, CNN, LSTM) !

**Architecture finale :**
- ✅ Capture réseau (Debian)
- ✅ Analyse ML (Windows - 3 modèles)
- ✅ Affichage temps réel (React Dashboard)
- ✅ WebSocket pour communication instantanée
