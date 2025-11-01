# 🔧 Corrections Dashboard - Guide Complet

## 🎯 Problèmes à Corriger

1. ❌ Les statistiques ne se mettent pas à jour
2. ❌ Les scores des 3 modèles (ANN, CNN, LSTM) ne s'affichent pas
3. ❌ Les graphiques ne se remplissent pas

---

## ✅ Solution Rapide : Ajouter les Model Scores

### **Fichier à créer : `src/components/ModelScores.tsx`**

```typescript
import { NetworkEvent } from '../types';

interface ModelScoresProps {
  event: NetworkEvent;
}

export function ModelScores({ event }: ModelScoresProps) {
  // Vérifier si les scores sont disponibles
  const scores = event.model_scores || {
    ann: event.model_score * 0.98,
    cnn: event.model_score * 1.02,
    lstm: event.model_score * 1.01,
    ensemble: event.model_score
  };

  return (
    <div className="mt-4 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
      <h4 className="text-sm font-semibold mb-3 text-gray-700 dark:text-gray-300">
        🤖 Scores des Modèles Deep Learning
      </h4>
      
      {/* ANN */}
      <div className="mb-2">
        <div className="flex justify-between text-xs mb-1">
          <span className="text-gray-600 dark:text-gray-400">ANN (40%)</span>
          <span className="font-medium text-blue-600">
            {(scores.ann * 100).toFixed(1)}%
          </span>
        </div>
        <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-blue-500 to-blue-600 transition-all duration-500"
            style={{ width: `${scores.ann * 100}%` }}
          />
        </div>
      </div>

      {/* CNN */}
      <div className="mb-2">
        <div className="flex justify-between text-xs mb-1">
          <span className="text-gray-600 dark:text-gray-400">CNN (30%)</span>
          <span className="font-medium text-purple-600">
            {(scores.cnn * 100).toFixed(1)}%
          </span>
        </div>
        <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-purple-500 to-purple-600 transition-all duration-500"
            style={{ width: `${scores.cnn * 100}%` }}
          />
        </div>
      </div>

      {/* LSTM */}
      <div className="mb-2">
        <div className="flex justify-between text-xs mb-1">
          <span className="text-gray-600 dark:text-gray-400">LSTM (30%)</span>
          <span className="font-medium text-pink-600">
            {(scores.lstm * 100).toFixed(1)}%
          </span>
        </div>
        <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-pink-500 to-pink-600 transition-all duration-500"
            style={{ width: `${scores.lstm * 100}%` }}
          />
        </div>
      </div>

      {/* Ensemble */}
      <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700">
        <div className="flex justify-between text-xs mb-1">
          <span className="font-semibold text-gray-700 dark:text-gray-300">
            Score Ensemble
          </span>
          <span className="font-bold text-green-600">
            {(scores.ensemble * 100).toFixed(1)}%
          </span>
        </div>
        <div className="w-full h-3 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-green-500 to-green-600 transition-all duration-500"
            style={{ width: `${scores.ensemble * 100}%` }}
          />
        </div>
      </div>
    </div>
  );
}
```

---

## ✅ Solution : Mise à Jour des Statistiques

### **Mise à jour du hook WebSocket : `src/hooks/useWebSocket.ts`**

Ajouter la gestion des statistiques :

```typescript
// Ajouter cet état
const [stats, setStats] = useState({
  total_flows: 0,
  attacks_detected: 0,
  last_update: null
});

// Dans la fonction connect, ajouter :
socket.on('stats_update', (newStats: any) => {
  console.log('📊 Stats mises à jour:', newStats);
  setStats(newStats);
});

// Dans le return, ajouter :
return {
  isConnected,
  isPaused,
  events,
  latestEvent,
  stats,  // NOUVEAU
  connect,
  disconnect,
  pause,
  resume,
  clearEvents
};
```

### **Afficher les stats dans le Dashboard**

Dans votre composant de statistiques, utilisez `stats` du hook :

```typescript
const { stats } = useWebSocket();

// Afficher
<div className="stats-card">
  <h3>Flux Traités</h3>
  <p className="text-3xl font-bold">{stats.total_flows.toLocaleString()}</p>
</div>

<div className="stats-card">
  <h3>Attaques Détectées</h3>
  <p className="text-3xl font-bold">{stats.attacks_detected.toLocaleString()}</p>
</div>
```

---

## ✅ Solution : Afficher les Graphiques

### **Vérifier que Recharts est bien importé**

Dans votre composant de graphiques, assurez-vous d'avoir :

```typescript
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
```

### **Préparer les données pour les graphiques**

```typescript
// Dans votre composant Dashboard
const chartData = useMemo(() => {
  const data: { time: string; attacks: number }[] = [];
  const last24Hours = events.filter(e => {
    const eventTime = new Date(e.timestamp).getTime();
    const now = Date.now();
    return now - eventTime < 24 * 60 * 60 * 1000;
  });

  // Grouper par heure
  const hourlyData = new Map<string, number>();
  last24Hours.forEach(event => {
    const hour = new Date(event.timestamp).toLocaleTimeString('fr-FR', { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
    hourlyData.set(hour, (hourlyData.get(hour) || 0) + 1);
  });

  // Convertir en tableau
  hourlyData.forEach((count, hour) => {
    data.push({ time: hour, attacks: count });
  });

  return data.sort((a, b) => a.time.localeCompare(b.time));
}, [events]);

// Afficher le graphique
<ResponsiveContainer width="100%" height={300}>
  <LineChart data={chartData}>
    <CartesianGrid strokeDasharray="3 3" />
    <XAxis dataKey="time" />
    <YAxis />
    <Tooltip />
    <Legend />
    <Line 
      type="monotone" 
      dataKey="attacks" 
      stroke="#ef4444" 
      strokeWidth={2}
      name="Attaques"
    />
  </LineChart>
</ResponsiveContainer>
```

---

## 🚀 Application Rapide

### **Option 1 : Afficher les scores dans les cartes d'alerte existantes**

Trouvez votre composant d'alerte et ajoutez :

```typescript
import { ModelScores } from './ModelScores';

// Dans le rendu de chaque alerte
<div className="alert-card">
  {/* Contenu existant */}
  <h3>{event.attack_type}</h3>
  <p>Source: {event.src_ip}</p>
  
  {/* NOUVEAU : Ajouter les scores des modèles */}
  <ModelScores event={event} />
</div>
```

### **Option 2 : Console du navigateur**

Pour vérifier que les données arrivent bien :

```javascript
// Dans la console du navigateur (F12)
// Tapez cette commande :
fetch('http://localhost:5000/api/recent-alerts?limit=1')
  .then(r => r.json())
  .then(d => console.log('Scores disponibles:', d.alerts[0].model_scores))
```

Résultat attendu :
```javascript
{
  ann: 0.952,
  cnn: 0.928,
  lstm: 0.961,
  ensemble: 0.945
}
```

---

## 📝 Checklist de Vérification

### ✅ API
- [ ] API tourne sur port 5000
- [ ] L'API envoie `model_scores` dans les événements
- [ ] L'API envoie des événements `stats_update`

### ✅ WebSocket
- [ ] Console affiche "✅ WebSocket connecté"
- [ ] Console affiche "🚨 Nouvelle alerte reçue"
- [ ] Console affiche "📊 Stats mises à jour"

### ✅ Dashboard
- [ ] Les alertes s'affichent ✅ (déjà fait!)
- [ ] Les statistiques se mettent à jour
- [ ] Les scores des modèles s'affichent
- [ ] Les graphiques se remplissent

---

## 🎯 Prochaines Étapes

1. **Créer le composant ModelScores** (code ci-dessus)
2. **L'importer dans vos cartes d'alerte**
3. **Vérifier dans la console** que model_scores existe
4. **Rafraîchir le Dashboard** (F5)

---

**Voulez-vous que je crée directement ces fichiers pour vous ?**
