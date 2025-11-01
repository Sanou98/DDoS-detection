# 📊 Guide : Afficher les Scores des 3 Modèles dans le Dashboard

## 🎯 Objectif
Afficher les scores individuels de ANN, CNN et LSTM pour chaque alerte DDoS.

---

## 📦 Données disponibles

Maintenant, chaque alerte contient :

```json
{
  "event_id": "...",
  "attack_type": "syn_flood",
  "src_ip": "45.123.67.89",
  "dst_ip": "192.168.1.15",
  "model_score": 0.945,  // Score ensemble
  
  // NOUVEAU : Scores individuels
  "model_scores": {
    "ann": 0.952,      // 40% poids
    "cnn": 0.928,      // 30% poids  
    "lstm": 0.961,     // 30% poids
    "ensemble": 0.945  // Score final
  },
  ...
}
```

---

## 🎨 Où afficher les scores dans le Dashboard ?

### Option 1 : Dans chaque carte d'alerte

```jsx
// Dans votre composant Alert Card
<div className="alert-card">
  <h3>{alert.attack_type}</h3>
  <p>Source: {alert.src_ip}</p>
  <p>Score: {alert.model_score.toFixed(3)}</p>
  
  {/* NOUVEAU : Scores des modèles */}
  {alert.model_scores && (
    <div className="model-scores">
      <h4>🤖 Scores des Modèles</h4>
      <div className="score-bar">
        <span>ANN (40%)</span>
        <div className="progress">
          <div 
            className="progress-fill" 
            style={{width: `${alert.model_scores.ann * 100}%`}}
          />
        </div>
        <span>{(alert.model_scores.ann * 100).toFixed(1)}%</span>
      </div>
      
      <div className="score-bar">
        <span>CNN (30%)</span>
        <div className="progress">
          <div 
            className="progress-fill" 
            style={{width: `${alert.model_scores.cnn * 100}%`}}
          />
        </div>
        <span>{(alert.model_scores.cnn * 100).toFixed(1)}%</span>
      </div>
      
      <div className="score-bar">
        <span>LSTM (30%)</span>
        <div className="progress">
          <div 
            className="progress-fill" 
            style={{width: `${alert.model_scores.lstm * 100}%`}}
          />
        </div>
        <span>{(alert.model_scores.lstm * 100).toFixed(1)}%</span>
      </div>
      
      <div className="score-bar ensemble">
        <span><strong>Ensemble</strong></span>
        <div className="progress">
          <div 
            className="progress-fill ensemble" 
            style={{width: `${alert.model_scores.ensemble * 100}%`}}
          />
        </div>
        <span><strong>{(alert.model_scores.ensemble * 100).toFixed(1)}%</strong></span>
      </div>
    </div>
  )}
</div>
```

### Option 2 : Section séparée "Performance des Modèles"

```jsx
// Composant ModelPerformance.jsx
export function ModelPerformance({ alerts }) {
  // Calculer la moyenne des scores
  const avgScores = alerts.reduce((acc, alert) => {
    if (alert.model_scores) {
      acc.ann += alert.model_scores.ann;
      acc.cnn += alert.model_scores.cnn;
      acc.lstm += alert.model_scores.lstm;
      acc.count++;
    }
    return acc;
  }, { ann: 0, cnn: 0, lstm: 0, count: 0 });

  if (avgScores.count === 0) return null;

  const ann = (avgScores.ann / avgScores.count * 100).toFixed(1);
  const cnn = (avgScores.cnn / avgScores.count * 100).toFixed(1);
  const lstm = (avgScores.lstm / avgScores.count * 100).toFixed(1);

  return (
    <div className="model-performance">
      <h3>🤖 Performance Moyenne des Modèles</h3>
      
      <div className="model-stat">
        <div className="model-name">
          <span className="icon">🧠</span>
          <span>ANN (Artificial Neural Network)</span>
        </div>
        <div className="score-display">
          <div className="progress-bar">
            <div 
              className="fill ann" 
              style={{width: `${ann}%`}}
            />
          </div>
          <span className="value">{ann}%</span>
        </div>
      </div>

      <div className="model-stat">
        <div className="model-name">
          <span className="icon">🔲</span>
          <span>CNN (Convolutional Neural Network)</span>
        </div>
        <div className="score-display">
          <div className="progress-bar">
            <div 
              className="fill cnn" 
              style={{width: `${cnn}%`}}
            />
          </div>
          <span className="value">{cnn}%</span>
        </div>
      </div>

      <div className="model-stat">
        <div className="model-name">
          <span className="icon">🔄</span>
          <span>LSTM (Long Short-Term Memory)</span>
        </div>
        <div className="score-display">
          <div className="progress-bar">
            <div 
              className="fill lstm" 
              style={{width: `${lstm}%`}}
            />
          </div>
          <span className="value">{lstm}%</span>
        </div>
      </div>
    </div>
  );
}
```

---

## 🎨 CSS pour les barres de progression

```css
/* Scores des modèles */
.model-scores {
  margin-top: 1rem;
  padding: 1rem;
  background: rgba(0, 0, 0, 0.05);
  border-radius: 8px;
}

.model-scores h4 {
  margin-bottom: 0.75rem;
  font-size: 0.875rem;
  color: #666;
}

.score-bar {
  display: grid;
  grid-template-columns: 80px 1fr 60px;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.score-bar span {
  font-size: 0.75rem;
  color: #666;
}

.progress {
  height: 8px;
  background: #e5e7eb;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #3b82f6, #2563eb);
  transition: width 0.3s ease;
}

.score-bar.ensemble .progress-fill {
  background: linear-gradient(90deg, #10b981, #059669);
}

/* Performance section */
.model-performance {
  padding: 1.5rem;
  background: white;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.model-stat {
  margin-bottom: 1rem;
}

.model-name {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
  font-size: 0.875rem;
  font-weight: 500;
}

.score-display {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.progress-bar {
  flex: 1;
  height: 12px;
  background: #e5e7eb;
  border-radius: 6px;
  overflow: hidden;
}

.fill {
  height: 100%;
  transition: width 0.5s ease;
  border-radius: 6px;
}

.fill.ann {
  background: linear-gradient(90deg, #3b82f6, #2563eb);
}

.fill.cnn {
  background: linear-gradient(90deg, #8b5cf6, #7c3aed);
}

.fill.lstm {
  background: linear-gradient(90deg, #ec4899, #db2777);
}

.value {
  min-width: 50px;
  text-align: right;
  font-weight: 600;
  color: #374151;
}
```

---

## 🚀 Test Rapide

### 1. Vérifier que l'API envoie bien les scores

```powershell
curl http://localhost:5000/api/recent-alerts?limit=1 | ConvertFrom-Json | Select-Object -ExpandProperty alerts | Select-Object -ExpandProperty model_scores
```

Résultat attendu :
```
ann      : 0.952
cnn      : 0.928
lstm     : 0.961
ensemble : 0.945
```

### 2. Dans la console du navigateur (F12)

```javascript
// Vérifier les données WebSocket
// Vous devriez voir dans les logs :
{
  event: 'new_detection',
  model_scores: {
    ann: 0.952,
    cnn: 0.928,
    lstm: 0.961,
    ensemble: 0.945
  }
}
```

---

## ✅ Prochaines Étapes

**Pour afficher maintenant :**

1. **Redémarrer l'API** (pour charger le code mis à jour)
2. **Relancer le test** : `python test_incoming_data.py`
3. **Ouvrir la console du navigateur** (F12)
4. **Vérifier** que `model_scores` apparaît dans les événements

**Pour une intégration complète :**

1. Modifier votre composant React d'alerte
2. Ajouter le CSS
3. Afficher les barres de progression

---

## 📝 Résumé

✅ **L'API envoie maintenant :**
- Score ANN (40% poids)
- Score CNN (30% poids)
- Score LSTM (30% poids)
- Score Ensemble (pondéré)

✅ **Affichage disponible :**
- Barres de progression par modèle
- Pourcentage de confiance
- Score final ensemble

✅ **Design moderne avec :**
- Dégradés de couleur par modèle
- Animation fluide
- Responsive

---

**Voulez-vous que je vous aide à intégrer cela dans votre composant React existant ?**
