# 🖥️ Dashboard DDoS Detection - Guide des Fonctionnalités

## 🎯 Vue d'ensemble

Le Dashboard affiche en temps réel les attaques DDoS détectées par les 3 modèles Deep Learning (ANN, CNN, LSTM).

---

## 📊 Structure du Dashboard

### **1. En-tête**

```
┌────────────────────────────────────────────────────────┐
│ 🛡️ DDoS Detection Dashboard                           │
│                                    🟢 Connected  🌓 Mode│
└────────────────────────────────────────────────────────┘
```

- **Indicateur de connexion** : 🟢 Vert = Connecté à l'API
- **Mode sombre/clair** : Basculer l'apparence

---

### **2. Cartes Statistiques (KPI)**

```
┌──────────────────┬──────────────────┬──────────────────┐
│ 📊 FLUX TRAITÉS  │ 🚨 ATTAQUES      │ ⏰ DERNIÈRE MAJ  │
│    2,458         │    347 (14.1%)   │  Il y a 2s       │
└──────────────────┴──────────────────┴──────────────────┘
```

**Données en temps réel :**
- Total de flux réseau analysés
- Nombre et % d'attaques détectées
- Horodatage de la dernière mise à jour

---

### **3. Alertes en Temps Réel**

```
╔═══════════════════════════════════════════════════════╗
║        🚨 ALERTE DDOS DÉTECTÉE - CRITIQUE            ║
╠═══════════════════════════════════════════════════════╣
║ Type        : SYN Flood                              ║
║ Source      : 45.123.67.89 (CN) 🇨🇳                  ║
║ Destination : 192.168.1.15:80                        ║
║ Timestamp   : 2025-10-22 16:05:34                    ║
║                                                       ║
║ 🤖 Scores des Modèles :                              ║
║ ├─ ANN  : 95.2% (40% poids) ✅                       ║
║ ├─ CNN  : 92.8% (30% poids) ✅                       ║
║ └─ LSTM : 96.1% (30% poids) ✅                       ║
║                                                       ║
║ 📊 Score Ensemble : 94.5%                            ║
║ 📦 Paquets : 1,245 | Octets : 78,450                 ║
║ ⏱️  Durée : 5.2s                                      ║
║                                                       ║
║ [Acquitter] [Détails] [Bloquer IP]                   ║
╚═══════════════════════════════════════════════════════╝
```

**Informations affichées :**
- Type d'attaque (SYN, UDP, ICMP, Mixed)
- IP source et pays (avec drapeau)
- IP et port de destination
- **Scores individuels des 3 modèles** ⭐
- **Score d'ensemble pondéré**
- Statistiques du trafic
- Actions possibles

---

### **4. Timeline des Attaques**

```
Attaques dans le temps
─────────────────────────

      │
 100  │         ╱╲
      │        ╱  ╲     ╱╲
  50  │   ╱╲  ╱    ╲   ╱  ╲
      │  ╱  ╲╱      ╲ ╱    ╲
   0  │_╱____________╲╱______╲___
      └────────────────────────────
       10:00  11:00  12:00  13:00
       
```

**Graphique linéaire** montrant :
- Nombre d'attaques par intervalle de temps
- Pics d'activité
- Tendances

---

### **5. Distribution des Types d'Attaques**

```
        Types d'Attaques
        ─────────────────
        
           ╱───╲
          │     │  40% SYN Flood
          │     │
          │  ●  │  30% UDP Flood
          │     │
          │     │  20% ICMP Flood
          │     │
           ╲───╱   10% Mixte
```

**Camembert** avec :
- Pourcentage de chaque type
- Couleurs distinctes
- Légende interactive

---

### **6. Performance des Modèles**

```
🤖 Performance en Temps Réel
────────────────────────────

ANN (Artificial Neural Network)
█████████████████░░ 94.2%

CNN (Convolutional Neural Network)  
████████████████░░░ 91.8%

LSTM (Long Short-Term Memory)
██████████████████░ 95.7%

ENSEMBLE (Pondéré)
██████████████████░ 94.5%
```

**Barres de progression** montrant :
- Score de confiance de chaque modèle
- Score d'ensemble final
- Mise à jour en temps réel

---

### **7. Carte Géographique des Sources**

```
        ORIGINES DES ATTAQUES
        ─────────────────────
        
   🌍 Carte du monde avec points
   
   Pays    │ Attaques │ %
   ────────┼──────────┼─────
   🇨🇳 CN   │   145    │ 42%
   🇷🇺 RU   │    89    │ 26%
   🇺🇸 US   │    56    │ 16%
   🇧🇷 BR   │    34    │ 10%
   Autres  │    23    │  6%
```

**Visualisation géographique** :
- Carte du monde interactive
- Points représentant les sources
- Top pays attaquants

---

### **8. Logs & Historique**

```
📜 Historique des Événements
────────────────────────────

16:05:34 │ 🔴 CRITIQUE │ SYN Flood   │ 45.123.67.89  → 192.168.1.15:80
16:04:12 │ 🟡 MOYEN    │ UDP Flood   │ 78.45.123.90  → 192.168.1.15:53
16:03:45 │ 🔴 CRITIQUE │ ICMP Flood  │ 123.45.67.89  → 192.168.1.15
16:02:18 │ 🟢 BAS      │ Port Scan   │ 90.123.45.67  → 192.168.1.15:22
```

**Journal** avec :
- Timestamp précis
- Niveau de sévérité (couleur)
- Type d'attaque
- Source → Destination
- Filtres et recherche

---

## 🎨 Thèmes et Personnalisation

### Mode Clair
```
┌────────────────────┐
│ ☀️  Fond blanc     │
│    Texte foncé    │
│    Graphiques     │
│    contrastés     │
└────────────────────┘
```

### Mode Sombre
```
┌────────────────────┐
│ 🌙 Fond sombre     │
│    Texte clair    │
│    Graphiques     │
│    néon           │
└────────────────────┘
```

---

## 🔧 Filtres et Options

### Barre de filtres
```
┌───────────────────────────────────────────────────┐
│ Période: [Dernière heure ▼] Type: [Tous ▼]       │
│ Sévérité: [Toutes ▼] Score: [> 80% ▼]            │
│                              [Rafraîchir] [Export]│
└───────────────────────────────────────────────────┘
```

**Filtres disponibles :**
- **Période** : Dernière heure, 24h, 7 jours, 30 jours, Personnalisée
- **Type** : SYN Flood, UDP Flood, ICMP Flood, Mixte
- **Sévérité** : Critique, Haute, Moyenne, Basse
- **Score** : Seuil de confiance du modèle

---

## 🚀 Actions Disponibles

### Sur une alerte
- **Acquitter** : Marquer comme traitée
- **Détails** : Voir les informations complètes
- **Bloquer IP** : Ajouter à la liste de blocage
- **Exporter** : Télécharger les données

### Globales
- **Pause/Reprendre** : Mettre en pause le flux temps réel
- **Effacer** : Nettoyer l'historique
- **Exporter CSV** : Toutes les alertes
- **Paramètres** : Configuration du Dashboard

---

## 📱 Responsive Design

### Desktop (1920x1080)
```
┌────────────────────────────────────────┐
│ Header                                 │
├──────┬──────┬──────┬──────────────────┤
│ KPI1 │ KPI2 │ KPI3 │ Alertes (droite) │
├──────┴──────┴──────┤                  │
│ Timeline graphique │                  │
├────────────────────┤                  │
│ Types (camembert)  │                  │
└────────────────────┴──────────────────┘
```

### Tablette (768x1024)
```
┌──────────────────┐
│ Header           │
├──────┬──────────┤
│ KPI1 │ KPI2/3   │
├──────┴──────────┤
│ Alertes         │
├─────────────────┤
│ Timeline        │
└─────────────────┘
```

### Mobile (375x667)
```
┌────────────┐
│ Header     │
├────────────┤
│ KPIs       │
│ (vertical) │
├────────────┤
│ Alertes    │
│ (scroll)   │
└────────────┘
```

---

## 🎯 WebSocket en Temps Réel

**Événements reçus :**

```javascript
// Nouvelle détection
{
  event: 'new_detection',
  data: {
    attack_type: 'syn_flood',
    src_ip: '45.123.67.89',
    dst_ip: '192.168.1.15',
    scores: {
      ann: 0.952,
      cnn: 0.928,
      lstm: 0.961,
      ensemble: 0.945
    },
    ...
  }
}

// Mise à jour des stats
{
  event: 'stats_update',
  data: {
    total_flows: 2458,
    attacks_detected: 347,
    last_update: '2025-10-22T16:05:34'
  }
}
```

---

## 🎉 Fonctionnalités Avancées

### Notifications Desktop
```
┌────────────────────────────┐
│ 🚨 DDoS Detection         │
│────────────────────────────│
│ Attaque SYN Flood détectée│
│ Source: 45.123.67.89 (CN) │
│ Confiance: 94.5%          │
└────────────────────────────┘
```

### Alertes sonores
- Bip pour attaque critique
- Son différent par type
- Désactivable

### Export automatique
- CSV toutes les heures
- JSON pour intégration
- PDF pour rapports

---

## 🔥 Exemple Complet avec Données

Une fois que vous lancerez le test (`python test_incoming_data.py`), vous verrez :

1. ✅ Les 3 KPI se mettre à jour
2. ✅ Des alertes apparaître en cascade
3. ✅ Les graphiques se remplir
4. ✅ La carte géographique s'animer
5. ✅ Les scores des modèles s'afficher
6. ✅ Le log défiler en temps réel

**C'est magique ! 🎩✨**

---

**Prêt à tester avec de vraies données une fois l'entraînement terminé ! 🚀**
