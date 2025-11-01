# ✅ Checklist de Vérification du Dashboard

## 🎯 Ce qui a été intégré

### ✅ 1. Scores des Modèles (ANN, CNN, LSTM)
- Chaque carte d'alerte affiche maintenant 4 barres de progression :
  - 🔵 **ANN** (40%) - Réseau de neurones artificiels
  - 🟣 **CNN** (30%) - Réseau convolutionnel  
  - 🩷 **LSTM** (30%) - Mémoire à long terme
  - 🟢 **Ensemble** - Score final combiné

### ✅ 2. Graphiques Statistiques
Nouvelle section en bas du dashboard avec 3 graphiques :
- 📊 **Distribution des attaques par type** (barres)
- 🥧 **Répartition circulaire** des types d'attaques
- 📈 **Performances des modèles** Deep Learning

### ✅ 3. KPIs en Temps Réel
Les 5 cartes KPI sont maintenant calculées depuis les vraies données :
- Attaques actives
- Paquets/sec moyens
- Requêtes/sec
- IPs uniques bloquées
- Précision moyenne du modèle

---

## 🔍 Étapes de Vérification

### 1️⃣ Ouvrir le Dashboard
```
URL: http://localhost:3000
```
Déjà ouvert dans votre navigateur ? Rafraîchissez avec `Ctrl+R`

### 2️⃣ Vérifier la Console (F12)
Vous devriez voir :
```
✅ Connexion au WebSocket: http://localhost:5000
✅ WebSocket connecté!
```

Si déconnecté, vérifiez que l'API Flask tourne sur le port 5000.

### 3️⃣ Vérifier les Alertes
Dans le flux d'alertes, cliquez sur une carte.
Vous devriez voir une section :

```
🤖 Scores des Modèles Deep Learning
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ANN (40%)     [████████] 87.3%
CNN (30%)     [█████████] 89.5%
LSTM (30%)    [██████████] 91.2%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Score Ensemble [█████████] 89.1%
```

### 4️⃣ Faire Défiler Vers le Bas
Une nouvelle section **"Analyses et statistiques"** doit apparaître avec :
- Graphique à barres des types d'attaques
- Graphique circulaire de répartition
- Graphique horizontal des performances des modèles

### 5️⃣ Vérifier les KPIs (en haut)
Les 5 cartes doivent afficher des valeurs réelles (pas 0) si des alertes sont reçues.

---

## 🚀 Pour Tester Immédiatement

### Option A : Avec l'API qui tourne
Si l'API Flask est déjà lancée, les alertes arrivent automatiquement.

### Option B : Simuler des Alertes
```powershell
# Dans un nouveau terminal PowerShell
cd "C:\Users\Sanou\Documents\MEMOIRE_M2\pratique\DDoS Detection Dashboard"
python test_alerts.py
```

Vous verrez des alertes arriver en temps réel sur le dashboard.

---

## 🐛 Problèmes Courants

### ❌ Les scores ne s'affichent pas
**Solution** : L'API doit être relancée pour envoyer le nouveau format avec `model_scores`.

```powershell
# Arrêter l'API actuelle (Ctrl+C)
# Relancer
python api\ddos_api.py
```

### ❌ Les graphiques sont vides
**Cause** : Pas assez d'événements reçus.

**Solution** : Lancez `python test_alerts.py` pour générer des données.

### ❌ Erreur "recharts is not defined"
**Cause** : Bibliothèque non installée.

**Solution** :
```powershell
npm install recharts
```

### ❌ Le dashboard ne se rafraîchit pas
**Solution** : `Ctrl+R` dans le navigateur

---

## 📸 Ce Que Vous Devriez Voir

### En Haut
```
┌─────────────┬─────────────┬─────────────┬─────────────┬─────────────┐
│  🛡️ 12      │  📊 250K    │  📈 75K     │  👥 48      │  🎯 94.2%   │
│ Attaques    │ Paquets/sec │ Requêtes/s  │ IPs bloqués │ Précision   │
└─────────────┴─────────────┴─────────────┴─────────────┴─────────────┘
```

### Au Centre
```
┌──────────────────────────────────────────────┐
│ 📈 Graphique du trafic réseau                │
├──────────────────────────────────────────────┤
│ 🚨 Flux d'alertes actives                    │
│                                              │
│ ┌────────────────────────────────────────┐  │
│ │ 🔴 SYN FLOOD                           │  │
│ │ 192.168.1.50 → 192.168.1.15:80         │  │
│ │                                        │  │
│ │ 🤖 Scores des Modèles:                 │  │
│ │ ANN  [██████████] 87.3%                │  │
│ │ CNN  [███████████] 89.5%               │  │
│ │ LSTM [████████████] 91.2%              │  │
│ │ Ensemble [█████████] 89.1%             │  │
│ └────────────────────────────────────────┘  │
└──────────────────────────────────────────────┘
```

### En Bas
```
┌──────────────────────────────────────────────┐
│ 📊 Analyses et statistiques                  │
├──────────────────────────────────────────────┤
│ ┌──────────────┐  ┌──────────────┐          │
│ │ Graphique    │  │ Graphique    │          │
│ │ à barres     │  │ circulaire   │          │
│ └──────────────┘  └──────────────┘          │
│ ┌──────────────────────────────┐            │
│ │ Performances des modèles     │            │
│ └──────────────────────────────┘            │
└──────────────────────────────────────────────┘
```

---

## ✨ Modifications Finales

### Fichiers Modifiés :
1. ✅ `src/types/index.ts` - Ajout du type `model_scores`
2. ✅ `src/components/AlertCard.tsx` - Intégration du composant ModelScores
3. ✅ `src/pages/Dashboard.tsx` - KPIs réels + section graphiques
4. ✅ `src/components/AttackStatsChart.tsx` - Nouveau composant créé
5. ✅ `package.json` - Dépendance recharts ajoutée

### Aucune Modification Nécessaire :
- ❌ API backend (déjà configurée pour envoyer les scores)
- ❌ Configuration WebSocket
- ❌ Scripts de test

---

## 🎉 Résultat Final

Votre dashboard affiche maintenant :
- ✅ Les scores individuels de chaque modèle (ANN, CNN, LSTM)
- ✅ Des graphiques statistiques interactifs
- ✅ Des KPIs calculés en temps réel
- ✅ Des mises à jour fluides via WebSocket

**Tout est prêt pour la démo !** 🚀

---

## 📞 Actions Immédiates

1. **Rafraîchir le navigateur** : `Ctrl+R` sur http://localhost:3000
2. **Ouvrir la console** : `F12` pour voir les logs WebSocket
3. **Scroller en bas** pour voir les graphiques statistiques
4. **Cliquer sur une alerte** pour voir les scores des modèles

Si vous voyez tout cela → **C'EST BON** ✅
