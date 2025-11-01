# 📋 Aide-Mémoire des Commandes

## 🚀 Commandes de base

### Installation initiale
```bash
npm install
```

### Démarrage du serveur de développement
```bash
npm run dev
```

### Compilation pour la production
```bash
npm run build
```

### Prévisualisation de la version de production
```bash
npm run preview
```

### Vérification du code (linting)
```bash
npm run lint
```

## 📦 Gestion des dépendances

### Installer une nouvelle dépendance
```bash
npm install <nom-du-package>
```

Exemples :
```bash
npm install axios                    # Dépendance normale
npm install --save-dev @types/node  # Dépendance de développement
```

### Désinstaller une dépendance
```bash
npm uninstall <nom-du-package>
```

### Mettre à jour les dépendances
```bash
npm update                           # Toutes les dépendances
npm update <nom-du-package>         # Une dépendance spécifique
```

### Vérifier les dépendances obsolètes
```bash
npm outdated
```

### Nettoyer et réinstaller
```bash
rm -rf node_modules package-lock.json
npm install
```

## 🔧 Commandes Git (si vous utilisez Git)

### Initialiser un dépôt Git
```bash
git init
```

### Vérifier le statut
```bash
git status
```

### Ajouter des fichiers au staging
```bash
git add .                            # Tous les fichiers
git add src/App.tsx                 # Un fichier spécifique
```

### Créer un commit
```bash
git commit -m "Description du changement"
```

### Historique des commits
```bash
git log
git log --oneline                   # Version compacte
```

### Créer une branche
```bash
git branch nom-de-la-branche
git checkout nom-de-la-branche
# Ou en une seule commande :
git checkout -b nom-de-la-branche
```

### Fusionner une branche
```bash
git checkout main
git merge nom-de-la-branche
```

### Pousser vers un dépôt distant
```bash
git remote add origin <url-du-depot>
git push -u origin main
```

## 🐛 Dépannage

### Tuer un processus sur un port (si le port est bloqué)

**Windows :**
```bash
npx kill-port 3000
```

**Mac/Linux :**
```bash
lsof -ti:3000 | xargs kill -9
```

### Vider le cache de npm
```bash
npm cache clean --force
```

### Vérifier les versions installées
```bash
node --version
npm --version
```

### Réinstaller Node.js
Si vous rencontrez des problèmes persistants, téléchargez la dernière version LTS depuis :
https://nodejs.org/

## 📝 Commandes de développement courantes

### Lancer plusieurs terminaux
```bash
# Terminal 1 : Serveur de développement
npm run dev

# Terminal 2 : Linting en continu
npm run lint -- --watch
```

### Inspecter la taille du bundle
```bash
npm run build
npx vite-bundle-visualizer
```

### Formater tout le code avec Prettier (si configuré)
```bash
npx prettier --write .
```

## 🎯 Raccourcis VS Code utiles

| Action | Windows/Linux | macOS |
|--------|---------------|-------|
| Ouvrir le terminal | `` Ctrl + ` `` | `` Cmd + ` `` |
| Rechercher un fichier | `Ctrl + P` | `Cmd + P` |
| Recherche globale | `Ctrl + Shift + F` | `Cmd + Shift + F` |
| Commentaire ligne | `Ctrl + /` | `Cmd + /` |
| Formater le document | `Shift + Alt + F` | `Shift + Option + F` |
| Renommer symbole | `F2` | `F2` |
| Aller à la définition | `F12` | `F12` |
| Sauvegarder | `Ctrl + S` | `Cmd + S` |
| Dupliquer ligne | `Shift + Alt + ↓` | `Shift + Option + ↓` |

## 🌐 URLs importantes

| Service | URL | Description |
|---------|-----|-------------|
| Application | http://localhost:3000 | Dashboard principal |
| Vite DevTools | http://localhost:3000/__inspect/ | Inspection Vite (dev) |

## 🔐 Identifiants de connexion

| Rôle | Identifiant | Mot de passe |
|------|-------------|--------------|
| Administrateur | `admin` | `admin` |
| Analyste SOC | `analyst` | `analyst` |

## 📁 Structure des fichiers

```
ddos-detection-dashboard/
├── 📄 package.json          # Dépendances et scripts
├── 📄 vite.config.ts        # Configuration Vite
├── 📄 tsconfig.json         # Configuration TypeScript
├── 📄 index.html            # Point d'entrée HTML
├── 📄 main.tsx              # Bootstrap React
├── 📄 App.tsx               # Composant principal
├── 📁 components/           # Composants React
├── 📁 pages/                # Pages de l'application
├── 📁 hooks/                # Hooks personnalisés
├── 📁 lib/                  # Utilitaires
├── 📁 types/                # Types TypeScript
├── 📁 styles/               # Styles globaux
└── 📁 public/               # Assets statiques
```

## 💡 Conseils

### Développement efficace
1. Gardez le serveur de développement toujours actif
2. Utilisez le hot reload pour voir les changements instantanément
3. Vérifiez la console du navigateur pour les erreurs
4. Utilisez les DevTools React pour déboguer les composants

### Bonnes pratiques
1. Committez fréquemment vos changements
2. Écrivez des messages de commit descriptifs
3. Testez votre code avant de commit
4. Gardez vos dépendances à jour

### Organisation
1. Créez des branches pour les nouvelles fonctionnalités
2. Documentez votre code avec des commentaires
3. Respectez les conventions de nommage
4. Gardez vos composants petits et réutilisables

## 🆘 En cas de problème

### Erreur : "Cannot find module"
```bash
rm -rf node_modules package-lock.json
npm install
```

### Erreur : "Port already in use"
```bash
npx kill-port 3000
# Puis relancer :
npm run dev
```

### Erreur TypeScript
```bash
# Dans VS Code :
Ctrl/Cmd + Shift + P → "TypeScript: Restart TS Server"
```

### Le navigateur ne se rafraîchit pas
```bash
# Arrêter le serveur (Ctrl+C) puis :
npm run dev
```

### Problème de cache
```bash
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

## 📚 Documentation supplémentaire

- **Guide d'installation complet :** `INSTALLATION.md`
- **Configuration VS Code :** `VSCODE_SETUP.md`
- **Guide rapide :** `docs/QUICK_START.md`
- **Guidelines de développement :** `guidelines/Guidelines.md`

## 🎉 Commandes rapides

```bash
# Workflow typique
npm install          # Une seule fois
npm run dev          # À chaque session
# Développez...
npm run build        # Avant de déployer
```

---

**Gardez ce fichier à portée de main pendant votre développement ! 📌**
