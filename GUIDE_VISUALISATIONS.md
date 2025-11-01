# 📊 Guide d'Intégration des Visualisations et Statistiques

## 🎯 Résumé des Modifications

J'ai intégré l'affichage complet des scores des modèles Deep Learning (ANN, CNN, LSTM) et des graphiques statistiques dans votre dashboard React.

---

## ✅ Modifications Effectuées

### 1. **Types TypeScript Mis à Jour** (`src/types/index.ts`)

Ajout du champ `model_scores` dans l'interface `NetworkEvent` :

```typescript
export interface NetworkEvent {
  // ... champs existants
  model_scores?: {
    ann: number;      // Score ANN (40%)
    cnn: number;      // Score CNN (30%)
    lstm: number;     // Score LSTM (30%)
    ensemble: number; // Score final (moyenne pondérée)
  };
  // ...
}
```

### 2. **Composant ModelScores Intégré** (`src/components/AlertCard.tsx`)

Chaque carte d'alerte affiche maintenant :
- **4 barres de progression colorées** :
  - 🔵 ANN (bleu) - 40% de poids
  - 🟣 CNN (violet) - 30% de poids
  - 🩷 LSTM (rose) - 30% de poids
  - 🟢 Ensemble (vert) - Score final

Les scores sont affichés en pourcentage avec une animation fluide.

### 3. **Nouveau Composant AttackStatsChart** (`src/components/AttackStatsChart.tsx`)

Affiche 3 graphiques interactifs :

#### 📊 **Graphique à Barres - Distribution des Attaques**
- Nombre d'attaques par type (UDP flood, SYN flood, etc.)
- Score moyen de détection par type
- Axes avec labels inclinés pour meilleure lisibilité

#### 🥧 **Graphique Circulaire - Répartition**
- Pourcentage de chaque type d'attaque
- Couleurs distinctes pour chaque type
- Labels affichant le nom et le pourcentage

#### 📈 **Graphique Horizontal - Performance des Modèles**
- Scores moyens de chaque modèle (ANN, CNN, LSTM, Ensemble)
- Barres horizontales colorées selon le modèle
- Domaine de 0 à 100%

### 4. **Dashboard Mis à Jour** (`src/pages/Dashboard.tsx`)

#### KPIs Calculés en Temps Réel
Les métriques sont maintenant basées sur les vrais événements :

```typescript
- Attaques actives     → Nombre d'alertes "new"
- Paquets/sec          → Moyenne des packet_rate
- Requêtes/sec         → Estimation (30% des paquets)
- IPs bloquées         → Nombre d'IPs sources uniques
- Précision du modèle  → Moyenne des scores ensemble
```

#### Section Graphiques Ajoutée
Une nouvelle section "Analyses et statistiques" en bas du dashboard avec tous les graphiques.

---

## 🚀 Démarrage du Dashboard

### 1. **Vérifier l'API Backend**
L'API doit être en cours d'exécution et envoyer les événements avec les scores :

```powershell
# Vérifier que l'API fonctionne
curl http://localhost:5000/api/health
```

Réponse attendue :
```json
{
  "status": "healthy",
  "timestamp": "2025-10-22T...",
  "classifier_loaded": true
}
```

### 2. **Lancer le Dashboard**
```powershell
npm run dev
```

Le dashboard sera accessible sur : **http://localhost:3000**

### 3. **Simuler des Alertes (Test)**
Si vous voulez tester sans attendre les vraies données :

```powershell
python test_alerts.py
```

---

## 📱 Ce Que Vous Verrez

### Page Principale du Dashboard

#### **En Haut** : 5 Cartes KPI
- Attaques actives (avec tendance ↑/↓)
- Paquets/sec en temps réel
- Requêtes/sec
- IPs bloquées
- Précision du modèle (score ensemble moyen)

#### **Au Centre** : Graphique de Trafic + Flux d'Alertes
- Graphique temps réel du trafic réseau
- Liste scrollable des alertes
- Chaque alerte affiche maintenant **les 4 scores des modèles**

#### **À Droite** : Carte géographique + Distribution
- Carte mondiale des sources d'attaques
- Types d'attaques détectés
- Pays sources principaux

#### **En Bas** : Section "Analyses et statistiques"
- **Distribution des attaques par type** (barres)
- **Répartition circulaire** des types
- **Performances des modèles** Deep Learning

---

## 🎨 Codes Couleur des Modèles

```
ANN (Artificial Neural Network)  : 🔵 Bleu   (#3b82f6)
CNN (Convolutional Neural Net)   : 🟣 Violet (#8b5cf6)
LSTM (Long Short-Term Memory)    : 🩷 Rose   (#ec4899)
Ensemble (Score final pondéré)   : 🟢 Vert   (#10b981)
```

---

## 🔍 Vérification du Fonctionnement

### WebSocket Connecté
Dans la console du navigateur (F12), vous devriez voir :
```
✅ Connexion au WebSocket: http://localhost:5000
✅ WebSocket connecté!
🚨 Nouvelle alerte reçue: UDP_flood
📊 Stats mises à jour: {...}
```

### Scores Affichés
Chaque carte d'alerte doit montrer :
```
🤖 Scores des Modèles Deep Learning
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ANN (40%)     ██████████████ 87.3%
CNN (30%)     ████████████   89.5%
LSTM (30%)    █████████████  91.2%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Score Ensemble ███████████████ 89.1%
```

### Graphiques Interactifs
- Survolez les barres/secteurs → Tooltip avec détails
- Les graphiques s'adaptent à la taille de l'écran (responsive)
- Animations fluides lors des mises à jour

---

## 🐛 Dépannage

### Les scores ne s'affichent pas
**Cause** : L'API n'envoie pas le champ `model_scores`

**Solution** :
```python
# Vérifier dans ddos_api.py ligne 140-145
'model_scores': {
    'ann': float(ann_score),
    'cnn': float(cnn_score),
    'lstm': float(lstm_score),
    'ensemble': float(ensemble_score)
}
```

### Les graphiques ne s'affichent pas
**Cause** : Bibliothèque recharts non installée

**Solution** :
```powershell
npm install recharts
```

### Les KPIs restent à 0
**Cause** : Aucun événement reçu

**Solution** :
1. Vérifier la connexion WebSocket (console navigateur)
2. Lancer le script de test : `python test_alerts.py`
3. Vérifier que l'API fonctionne : `curl http://localhost:5000/api/health`

---

## 📊 Données en Production

### Flux Normal
```
Debian (Capture réseau) 
    → Convertit en CSV
    → Envoie à Windows (192.168.1.15)
        → ML Models (ANN/CNN/LSTM)
        → API Flask (ddos_api.py)
        → WebSocket
        → Dashboard React (localhost:3000)
```

### Ce Qui Est Analysé
- Chaque flux réseau est classifié par les 3 modèles
- Le score ensemble combine les 3 prédictions
- Si score > seuil → Alerte envoyée au dashboard
- Les statistiques sont mises à jour en temps réel

---

## 🎯 Prochaines Étapes

1. **Rafraîchir le Dashboard** : `Ctrl+R` dans le navigateur
2. **Tester avec des données réelles** depuis Debian
3. **Vérifier les scores des modèles** dans chaque alerte
4. **Explorer les graphiques** en bas du dashboard
5. **Surveiller les KPIs** qui se mettent à jour automatiquement

---

## 💡 Astuce

Pour voir toutes les fonctionnalités :
1. Ouvrez la console du navigateur (F12)
2. Lancez l'API backend si ce n'est pas déjà fait
3. Simulez des alertes avec `python test_alerts.py`
4. Observez les mises à jour en temps réel !

---

**Tout est maintenant prêt !** 🎉 
Le dashboard affiche les scores individuels des 3 modèles Deep Learning, les graphiques statistiques, et les KPIs en temps réel.
