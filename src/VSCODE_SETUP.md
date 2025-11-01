# 🎯 Guide de Configuration Visual Studio Code

## Étape 1 : Ouvrir le projet dans VS Code

### Option A : Depuis VS Code
1. Ouvrir VS Code
2. Fichier → Ouvrir le dossier
3. Sélectionner le dossier `ddos-detection-dashboard`

### Option B : Depuis le terminal
```bash
cd ddos-detection-dashboard
code .
```

## Étape 2 : Installer les extensions recommandées

VS Code affichera une notification pour installer les extensions recommandées.

**Cliquez sur "Install All"** ou installez-les manuellement :

1. **ESLint** - Pour la vérification du code
2. **Prettier** - Pour le formatage automatique
3. **Tailwind CSS IntelliSense** - Pour l'autocomplétion Tailwind
4. **Auto Rename Tag** - Pour renommer automatiquement les balises HTML/JSX
5. **ES7+ React/Redux snippets** - Pour les snippets React

## Étape 3 : Ouvrir le terminal intégré

**Raccourci :** `` Ctrl + ` `` (Windows/Linux) ou `` Cmd + ` `` (Mac)

Ou via le menu : **Terminal → Nouveau terminal**

## Étape 4 : Installer les dépendances

Dans le terminal intégré de VS Code :

```bash
npm install
```

⏱️ Cette étape prend environ 2-3 minutes selon votre connexion internet.

## Étape 5 : Lancer le serveur de développement

```bash
npm run dev
```

Vous devriez voir :

```
  VITE v6.0.1  ready in 1234 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

## Étape 6 : Ouvrir l'application

Le navigateur s'ouvrira automatiquement à **http://localhost:3000**

Si ce n'est pas le cas, cliquez sur le lien dans le terminal en maintenant `Ctrl` (Windows/Linux) ou `Cmd` (Mac).

## 📂 Navigation dans le projet

### Fichiers principaux à connaître :

```
📁 Projet
├── 📄 App.tsx                    ← Point d'entrée principal
├── 📄 main.tsx                   ← Bootstrap React
├── 📁 pages/                     ← Pages de l'application
│   ├── Dashboard.tsx             ← Page principale
│   ├── Login.tsx                 ← Page de connexion
│   ├── TracesAndLogs.tsx         ← Filtrage et recherche
│   ├── ModelsAndAI.tsx           ← Monitoring ML
│   ├── Reports.tsx               ← Génération de rapports
│   └── Settings.tsx              ← Configuration
├── 📁 components/                ← Composants réutilisables
│   ├── DashboardLayout.tsx       ← Layout principal
│   ├── AlertCard.tsx             ← Carte d'alerte
│   ├── KPICard.tsx               ← Carte KPI
│   └── ui/                       ← Composants ShadCN
├── 📁 hooks/                     ← Hooks personnalisés
│   └── useWebSocket.ts           ← Simulation WebSocket
├── 📁 lib/                       ← Utilitaires
│   └── mock-data.ts              ← Générateur de données
├── 📁 types/                     ← Définitions TypeScript
│   └── index.ts                  ← Types de l'application
└── 📁 styles/                    ← Styles
    └── globals.css               ← Configuration Tailwind
```

## 🔧 Raccourcis VS Code utiles

### Navigation
- `Ctrl/Cmd + P` : Rechercher un fichier
- `Ctrl/Cmd + Shift + F` : Rechercher dans tous les fichiers
- `Ctrl/Cmd + B` : Afficher/masquer la barre latérale
- `Ctrl/Cmd + J` : Afficher/masquer le panneau

### Édition
- `Alt + Flèche haut/bas` : Déplacer une ligne
- `Shift + Alt + Flèche bas` : Dupliquer une ligne
- `Ctrl/Cmd + D` : Sélectionner l'occurrence suivante
- `Ctrl/Cmd + /` : Commenter/décommenter

### Terminal
- `` Ctrl/Cmd + ` `` : Afficher/masquer le terminal
- `Ctrl/Cmd + Shift + `` ` `` : Nouveau terminal

## 🎨 Configuration de l'éditeur

Le projet inclut des configurations VS Code pré-configurées :

### Formatage automatique
Le code est automatiquement formaté à la sauvegarde avec Prettier.

### Linting en direct
ESLint souligne automatiquement les erreurs en temps réel.

### Autocomplétion Tailwind
Tapez `class="` et appuyez sur `Ctrl + Espace` pour voir les suggestions Tailwind.

## 🐛 Débogage avec VS Code

### Ajouter un point d'arrêt
1. Cliquez dans la marge à gauche d'une ligne de code
2. Un point rouge apparaît

### Lancer le débogage
1. Ouvrir le panneau de débogage (`Ctrl/Cmd + Shift + D`)
2. Configurer un launch.json si nécessaire
3. Appuyer sur `F5` pour démarrer

### Console du navigateur
Pour voir les logs :
- Ouvrir les DevTools du navigateur (`F12`)
- Onglet "Console"

## 📊 Vue du projet dans VS Code

### Explorer de fichiers (à gauche)
- Parcourir tous les fichiers du projet
- Clic droit pour créer/renommer/supprimer

### Éditeur (centre)
- Onglets pour les fichiers ouverts
- Division de l'écran : `Ctrl/Cmd + \`

### Terminal (bas)
- Exécuter les commandes npm
- Voir les logs du serveur

### Panneau de recherche
- Rechercher dans tous les fichiers
- Remplacer en masse

## 🔄 Workflow de développement

### 1. Modifier un fichier
```
Ouvrir un fichier → Modifier → Ctrl/Cmd + S (sauvegarder)
```

### 2. Voir les changements
Le navigateur se recharge automatiquement (Hot Module Replacement)

### 3. Vérifier les erreurs
- Terminal : logs de compilation
- VS Code : soulignements rouges
- Navigateur : console des erreurs

### 4. Commiter (Git)
```bash
git add .
git commit -m "Description des changements"
```

## 📝 Commandes utiles dans le terminal

```bash
# Développement
npm run dev              # Lancer le serveur de développement
npm run build            # Compiler pour la production
npm run preview          # Prévisualiser la version de production

# Vérification
npm run lint             # Vérifier le code avec ESLint

# Gestion des dépendances
npm install <package>    # Installer une nouvelle dépendance
npm update               # Mettre à jour les dépendances
npm outdated             # Voir les dépendances obsolètes
```

## 🎯 Commencer le développement

### 1. Connectez-vous
- URL : http://localhost:3000
- Identifiant : `admin` / `admin`

### 2. Explorez l'interface
- Tableau de bord avec KPIs et alertes en temps réel
- Traces & Logs pour le filtrage avancé
- Modèles & IA pour le monitoring ML
- Rapports pour générer des documents
- Paramètres pour la configuration

### 3. Testez les fonctionnalités
- Cliquez sur une alerte pour voir les détails
- Pause/reprise du flux en direct
- Filtrez les événements
- Exportez en CSV
- Changez le thème (dark/light)

### 4. Modifiez le code
Exemples de modifications simples :

**Changer l'intervalle WebSocket :**
```typescript
// App.tsx, ligne ~40
eventInterval: 3000  // 3 secondes au lieu de 5
```

**Ajouter un KPI personnalisé :**
```typescript
// pages/Dashboard.tsx
<KPICard
  title="Nouveau KPI"
  value="123"
  icon={Activity}
  trend={5}
/>
```

**Modifier un style :**
```typescript
// Ajouter ou modifier des classes Tailwind
className="bg-blue-500 text-white rounded-lg p-4"
```

## 🆘 Résolution de problèmes

### Le serveur ne démarre pas
```bash
# Nettoyer et réinstaller
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Erreurs TypeScript
```bash
# Redémarrer le serveur TypeScript dans VS Code
Ctrl/Cmd + Shift + P → "TypeScript: Restart TS Server"
```

### Le port 3000 est déjà utilisé
```bash
# Tuer le processus sur le port 3000 (Windows)
npx kill-port 3000

# Ou changer le port dans vite.config.ts
server: { port: 3001 }
```

### Extensions ne fonctionnent pas
```
Ctrl/Cmd + Shift + P → "Developer: Reload Window"
```

### Format automatique ne fonctionne pas
Vérifier dans les paramètres VS Code :
```
File → Preferences → Settings
Rechercher "Format On Save" → Cocher la case
```

## 📚 Ressources utiles

### Documentation
- [React](https://react.dev/)
- [TypeScript](https://www.typescriptlang.org/docs/)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [Vite](https://vitejs.dev/guide/)
- [VS Code](https://code.visualstudio.com/docs)

### Raccourcis VS Code
- [Windows/Linux](https://code.visualstudio.com/shortcuts/keyboard-shortcuts-windows.pdf)
- [macOS](https://code.visualstudio.com/shortcuts/keyboard-shortcuts-macos.pdf)

### Support
- Consulter `/docs/QUICK_START.md` pour plus de détails
- Consulter `/guidelines/Guidelines.md` pour les conventions de code

## ✅ Checklist de configuration

- [ ] VS Code installé
- [ ] Extensions recommandées installées
- [ ] Node.js 18+ installé
- [ ] Dépendances npm installées (`npm install`)
- [ ] Serveur de développement lancé (`npm run dev`)
- [ ] Application accessible dans le navigateur
- [ ] Connexion réussie avec `admin/admin`
- [ ] Hot reload fonctionne (modifier un fichier et voir les changements)

## 🎉 Prêt à développer !

Vous êtes maintenant prêt à développer et personnaliser votre dashboard DDoS !

**Bon développement ! 🚀**
