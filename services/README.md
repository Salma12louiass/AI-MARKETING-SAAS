# AI Marketing SaaS - Microservices Architecture

Architecture de microservices IA pour la plateforme AI Marketing SaaS. Chaque service est indépendant et géré par un développeur différent.

---

## 🏗️ Architecture Globale

```
services/                          → Repository principal
├── text-gen/                      → Service de génération de texte
│   └── Développeur : Intisar
│
└── image-gen/                     → Service de génération d'images
    └── Développeur : Salma
```

**Principe :** Chaque service est **totalement indépendant** avec sa propre API, ses propres modèles et ses propres dépendances.

---

## 📋 Services

### 1. Text Generation Service (`text-gen/`)

**Développeur :** Intisar
**Port :** 8001
**Responsabilité :** Génération de texte marketing par IA

**Fonctionnalités :**
- Génération de texte (emails, posts, articles)
- Chat conversationnel
- Support multilingue (7 langues)
- Modèles : Phi-3 3.8B, Llama 3 8B, Mistral 7B

**Endpoints :**
- `POST /api/v1/generate/text` - Générer du texte
- `POST /api/v1/generate/chat` - Chat conversationnel
- `GET /api/v1/models` - Lister les modèles
- `GET /api/v1/health` - Health check

**Documentation :**
- [Cahier des charges Intisar](../CAHIER_CHARGE_INTISAR.md)
- [README du service](text-gen/README.md)

**Repository :** https://github.com/belal-allala/ai-marketing-saas-services/tree/main/services/text-gen

---

### 2. Image Generation Service (`image-gen/`)

**Développeur :** Salma
**Port :** 8002
**Responsabilité :** Génération d'images marketing par IA

**Fonctionnalités :**
- Génération d'images (produits, visuels, bannières)
- Édition d'images (à venir)
- Support multilingue (7 langues)
- Modèles : Stable Diffusion 1.5/2.1, SDXL, DeepFloyd IF

**Endpoints :**
- `POST /api/v1/generate/image` - Générer une image
- `POST /api/v1/generate/image/edit` - Éditer une image (à venir)
- `GET /api/v1/models` - Lister les modèles
- `GET /api/v1/health` - Health check

**Documentation :**
- [Cahier des charges Salma](../CAHIER_CHARGE_SALMA.md)
- [README du service](image-gen/README.md)

**Repository :** https://github.com/belal-allala/ai-marketing-saas-services/tree/main/services/image-gen

---

## 🚀 Démarrage Rapide

### Prérequis Communs

```bash
- Python 3.11+
- Docker (optionnel)
- Redis (pour le cache)
- 8-16GB RAM (selon service)
```

### Lancer un Service

```bash
# Exemple pour text-gen
cd services/text-gen
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### Avec Docker

```bash
# Text Generation Service
cd services/text-gen
docker-compose up

# Image Generation Service
cd services/image-gen
docker-compose up
```

---

## 🔄 Workflow Git

### Structure des Branches

```
main (protégée)
  ↑
  merge
  ↑
develop (branche de développement)
  ↑
  merge (après review)
  ↑
feature/xxx (branches des développeurs)
```

### Pour les Développeurs

**1. Cloner le repository**
```bash
git clone https://github.com/belal-allala/ai-marketing-saas-services.git
cd ai-marketing-saas-services/services
```

**2. Choisir son service**
```bash
# Intisar
cd text-gen

# Salma
cd image-gen
```

**3. Créer une branche feature**
```bash
git checkout -b feature/ma-fonctionnalite
```

**4. Coder, committer, pousser**
```bash
git add .
git commit -m "feat: add nouvelle fonctionnalite"
git push origin feature/ma-fonctionnalite
```

**5. Créer une Pull Request**
- Sur GitHub
- Base : `develop`
- Compare : `feature/ma-fonctionnalite`
- Demander review au Lead Developer

---

## 📊 Organisation des Sprints

### Text Generation Service (Intisar)
- **Sprint 1-2** : Fondations (17 points)
- **Sprint 3-4** : Fonctionnalités Core (20 points)
- **Sprint 5-6** : Production Ready (17 points)

### Image Generation Service (Salma)
- **Sprint 1-2** : Fondations (17 points)
- **Sprint 3-4** : Fonctionnalités Core (20 points)
- **Sprint 5-6** : Production Ready (17 points)

---

## 🔧 Configuration

### Variables d'Environnement

Chaque service a son propre `.env` :

**Text Gen :**
```bash
cd services/text-gen
cp .env.example .env
```

**Image Gen :**
```bash
cd services/image-gen
cp .env.example .env
```

### Ports

| Service | Port | Health Check |
|---------|------|--------------|
| text-gen | 8001 | http://localhost:8001/api/v1/health |
| image-gen | 8002 | http://localhost:8002/api/v1/health |

---

## 📚 Documentation

### Documentation Technique
- [Architecture Technique MVP](../GUIDE_TECHNIQUE_MVP.md)
- [Rapport Setup](../RAPPORT_SETUP.md)

### Cahiers des Charges
- [Cahier des charges - Intisar (Text Gen)](../CAHIER_CHARGE_INTISAR.md)
- [Cahier des charges - Salma (Image Gen)](../CAHIER_CHARGE_SALMA.md)

### Documentation des Services
- [Text Generation Service README](text-gen/README.md)
- [Image Generation Service README](image-gen/README.md)

---

## 🤝 Contribution

### Règles de Contribution

1. **Chaque service est indépendant**
   - Ne pas modifier un service qui n'est pas le vôtre
   - Respecter les frontières entre services

2. **Commits fréquents**
   - Minimum 2-3 commits par jour
   - Messages clairs (conventional commits)

3. **Code Review obligatoire**
   - Toute PR doit être review
   - Ne pas merger soi-même dans develop

4. **Tests requis**
   - Couverture de tests > 70%
   - Tests unitaires + intégration

---

## 📞 Support

### Canaux de Communication

**Slack :**
- `#dev-ai` - Discussions techniques
- `#general` - Annonces générales

**GitHub :**
- Issues pour bugs, questions
- Pull Requests pour review

**Direct :**
- Lead Developer : [Nom à définir]
- Scrum Master : [Votre Nom]

---

## 🎯 Objectifs de la Plateforme

### Phase 1 (Sprint 1-6) - Services Indépendants
- ✅ Service de génération de texte fonctionnel
- ✅ Service de génération d'images fonctionnel
- ✅ Chaque service déployé indépendamment
- ✅ Documentation complète

### Phase 2 (Sprint 7-9) - Intégration
- Service Gateway / API Gateway
- Authentification centralisée
- Monitoring unifié
- Dashboard global

### Phase 3 (Sprint 10-12) - Production
- Déploiement en production
- Scaling automatique
- Alerts avancés
- Analytics

---

## 📈 Progression Actuelle

### Text Generation Service (Intisar)
- ✅ Architecture définie
- ✅ Structure créée
- ✅ Cahier des charges rédigé
- ⏳ En attente du début du développement

### Image Generation Service (Salma)
- ✅ Architecture définie
- ✅ Structure créée
- ✅ Cahier des charges rédigé
- ⏳ En attente du début du développement

---

## 🚀 Prochaines Étapes

### Pour Intisar (Text Gen)
1. Lire [CAHIER_CHARGE_INTISAR.md](../CAHIER_CHARGE_INTISAR.md)
2. Installer l'environnement `text-gen/`
3. Lancer le service localement
4. Commencer Sprint 1

### Pour Salma (Image Gen)
1. Lire [CAHIER_CHARGE_SALMA.md](../CAHIER_CHARGE_SALMA.md)
2. Installer l'environnement `image-gen/`
3. Lancer le service localement
4. Commencer Sprint 1

### Pour le Scrum Master
1. Planifier les kickoffs meetings (30 min chacun)
2. Mettre en place les daily standups
3. Préparer le suivi des progrès
4. Créer les tableurs de tracking

---

**Version** : 1.0.0
**Date** : 27 Avril 2026
**Scrum Master** : [Votre Nom]
**Status** : 🚀 Prêt pour le développement

**Bonne chance à toute l'équipe ! 💪**
