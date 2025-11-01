# Guide d'Installation - DDoS Detection Dashboard

## 📋 Prérequis

- **Node.js** version 18.x ou supérieure
- **npm** version 9.x ou supérieure (ou **yarn** / **pnpm**)
- **Git** (optionnel, pour le contrôle de version)
- **Visual Studio Code** (recommandé)

## 🚀 Installation

### 1. Cloner ou télécharger le projet

Si vous utilisez Git :
```bash
git clone <votre-repo-url>
cd ddos-detection-dashboard
```

Ou décompressez simplement le dossier du projet.

### 2. Installer les dépendances

```bash
npm install
```

Ou avec yarn :
```bash
yarn install
```

Ou avec pnpm :
```bash
pnpm install
```

### 3. Lancer le serveur de développement

```bash
npm run dev
```

Le dashboard sera accessible à l'adresse : **http://localhost:3000**

## 🔐 Connexion

Utilisez l'un des comptes suivants pour vous connecter :

**Administrateur :**
- Nom d'utilisateur : `admin`
- Mot de passe : `admin`

**Analyste SOC :**
- Nom d'utilisateur : `analyst`
- Mot de passe : `analyst`

## 🛠️ Scripts disponibles

- `npm run dev` - Démarre le serveur de développement avec rechargement à chaud
- `npm run build` - Compile l'application pour la production dans `/dist`
- `npm run preview` - Prévisualise la version de production localement
- `npm run lint` - Vérifie le code avec ESLint

## 📦 Build pour la production

```bash
npm run build
```

Les fichiers compilés seront dans le dossier `/dist` et pourront être déployés sur n'importe quel serveur web statique.

## 🎨 Extensions VS Code recommandées

Le projet est pré-configuré avec les extensions suivantes (installées automatiquement si vous ouvrez le dossier dans VS Code) :

- **ESLint** - Linting du code
- **Prettier** - Formatage automatique
- **Tailwind CSS IntelliSense** - Autocomplétion pour Tailwind
- **Auto Rename Tag** - Renommage automatique des balises HTML/JSX
- **ES7+ React/Redux/React-Native snippets** - Snippets React

## 🔧 Configuration

### Variables d'environnement (optionnel)

Créez un fichier `.env` à la racine du projet si vous souhaitez personnaliser certains paramètres :

```env
VITE_API_URL=http://localhost:8000
VITE_WS_INTERVAL=5000
```

## 📁 Structure du projet

```
ddos-detection-dashboard/
├── components/          # Composants React réutilisables
│   ├── ui/             # Composants UI (ShadCN)
│   ├── AlertCard.tsx
│   ├── AttackInspector.tsx
│   ├── DashboardLayout.tsx
│   ├── GeoMap.tsx
│   ├── KPICard.tsx
│   └── LiveChart.tsx
├── pages/              # Pages principales de l'application
│   ├── Dashboard.tsx
│   ├── Login.tsx
│   ├── TracesAndLogs.tsx
│   ├── ModelsAndAI.tsx
│   ├── Reports.tsx
│   └── Settings.tsx
├── hooks/              # Hooks React personnalisés
│   └── useWebSocket.ts
├── lib/                # Utilitaires et helpers
│   └── mock-data.ts
├── types/              # Définitions TypeScript
│   └── index.ts
├── styles/             # Styles globaux
│   └── globals.css
└── App.tsx             # Composant principal
```

## 🐛 Dépannage

### Erreur : "Cannot find module"
```bash
rm -rf node_modules package-lock.json
npm install
```

### Port 3000 déjà utilisé
Modifiez le port dans `vite.config.ts` :
```typescript
server: {
  port: 3001, // Changez le port ici
}
```

### Problèmes avec Tailwind CSS
Assurez-vous que le fichier `styles/globals.css` est bien importé dans `main.tsx`.

## 📚 Documentation

- [React](https://react.dev/)
- [TypeScript](https://www.typescriptlang.org/)
- [Tailwind CSS v4](https://tailwindcss.com/)
- [Vite](https://vitejs.dev/)
- [Recharts](https://recharts.org/)
- [ShadCN UI](https://ui.shadcn.com/)

## 🤝 Support

Pour toute question ou problème :
1. Consultez la documentation dans `/docs`
2. Vérifiez les logs de la console du navigateur
3. Vérifiez les logs du terminal

## 📄 Licence

Ce projet est destiné à un usage interne pour les équipes SOC.

---

**Bon développement ! 🚀**
