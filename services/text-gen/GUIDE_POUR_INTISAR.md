# 🚀 GUIDE DE DÉMARRAGE RAPIDE - POUR INTISAR
## Comment commencer à développer sur le Service IA

---

## 📋 VOTRE PREMIÈRE JOURNÉE

Bonjour Intisar ! 👋 Bienvenue dans l'équipe AI Marketing SaaS.

**Votre rôle :** Développeuse IA/Python
**Responsabilité :** Service de génération de texte avec modèles open source
**Durée initiale :** Sprint 1-3 (6 semaines)

Ce guide vous explique comment **commencer immédiatement** à coder.

---

## 🎯 CE QUE VOUS DEVEZ FAIRE AUJOURD'HUI

### 1. Cloner et Configurer (15 min)

```bash
# 1. Cloner le repository (si ce n'est pas déjà fait)
cd "C:\Users\youcode\Desktop\conten gene\ai-marketing-saas\services\text-gen"

# 2. Vérifier que tous les fichiers sont là
dir
# Vous devez voir : app/, config/, tests/, requirements.txt, etc.

# 3. Créer l'environnement virtuel Python
python -m venv venv

# 4. Activer l'environnement
# Windows :
venv\Scripts\activate
# Mac/Linux :
source venv/bin/activate

# 5. Installer les dépendances (PREMIÈRE FOIS - 10-15 min)
pip install -r requirements.txt

# 6. Copier la configuration
copy .env.example .env
# Éditer .env si nécessaire (déjà configuré pour le dev)
```

### 2. Vérifier que ça Fonctionne (5 min)

```bash
# Lancer le service (en mode développement)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

**Ouvrir votre navigateur :** http://localhost:8001

Vous devriez voir :
- ✅ Page FastAPI avec "Text Generation Service"
- ✅ Documentation API : http://localhost:8001/docs
- ✅ Health check : http://localhost:8001/api/v1/health

### 3. Créer votre Branche Git (5 min)

```bash
# Vérifier que git est initialisé
git status

# Créer votre branche de travail
git checkout -b feature/initial-setup

# Ajouter tous les fichiers
git add .

# Premier commit
git commit -m "feat: add initial FastAPI text generation service"

# Pousser sur GitHub
git push -u origin feature/initial-setup
```

**IMPORTANT :** Toujours travailler sur votre branche `feature/*`, jamais sur `main` !

---

## 📚 COMPRENDRE L'ARCHITECTURE

### Structure du Code

```
app/
├── main.py                    → Entrée FastAPI
├── api/v1/endpoints.py        → Endpoints API
├── models/
│   ├── requests.py            → Modèles de requête (Pydantic)
│   └── responses.py           → Modèles de réponse
├── providers/
│   ├── base.py                 → Interface commune (STRATEGY PATTERN)
│   └── huggingface_provider.py → Implémentation HuggingFace
├── core/
│   ├── config.py               → Configuration centrale
│   ├── logging.py              → Logs structurés
│   └── exceptions.py           → Exceptions personnalisées
└── utils/
    └── (sera créé plus tard)     → Utilitaires divers
```

### Design Patterns à Comprendre

**1. Strategy Pattern (Providers)**
```python
# Permute facilement entre modèles
BaseLLMProvider (interface)
    ↓
HuggingFaceProvider (implémentation)
    ↓
OpenAIProvider (à ajouter plus tard)
```

**Pourquoi ?** Flexibilité ! Si vous voulez ajouter OpenAI plus tard, créez juste `OpenAIProvider` qui implémente `BaseLLMProvider`.

**2. Factory Pattern (Model Loading)**
```python
# Charge les modèles selon la config
model_id → MODEL_MAPPINGS → HuggingFace Model
```

**3. Repository Pattern (Cache)**
```python
# Abstraction du stockage (Redis)
CacheService.get()
CacheService.set()
```

---

## 🎨 VOTRE PREMIÈRE TÂCHE

### Sprint 1 - Jour 1 à 3

**Tâche :** Implémenter le HuggingFaceProvider

**Fichiers à modifier :**
- `app/providers/huggingface_provider.py` (déjà créé, à tester)

**À faire :**
1. ✅ Lire la base du code (déjà fait)
2. ⬜ Tester que l'interface `BaseLLMProvider` est correcte
3. ⬜ Vérifier que `HuggingFaceProvider` implémente toutes les méthodes requises
4. ⬜ Créer des tests unitaires

**Comment tester :**

```bash
# Dans un nouveau terminal (avec venv activé)
python

# Lancer Python en mode interactif
>>> from app.providers.huggingface_provider import HuggingFaceProvider
>>> provider = HuggingFaceProvider()
>>> provider.supports_model("phi-3-3.8b")
True  # ✅ Ça marche !

# Sortir de Python
exit()
```

---

## 🔄 VOTRE ROUTINE QUOTIDIENNE

### MATIN (9h00)

**1. Pull les derniers changements**
```bash
cd services/text-gen
git fetch origin
git checkout develop
git pull origin develop

# Si vous avez déjà une branche feature
git checkout feature/votre-branche
git merge develop
```

**2. Poster votre Daily Standup**

Sur Slack `#dev-ai` :

```
Hier j'ai : [ce que vous avez fait hier]
Aujourd'hui je vais : [ce que vous allez faire aujourd'hui]
Blockers : [ce qui vous bloque]
```

**3. Commencer à coder**

```bash
# S'assurer d'être sur votre branche feature
git branch  # Doit montrer feature/xxx

# Si non, créer une nouvelle branche
git checkout -b feature/nom-de-la-tache
```

### PENDANT LA JOURNÉE

**Coder et Committer régulièrement**

```bash
# Faire des changements...
# ...

# Committer souvent (2-3 fois par jour minimum)
git add .
git commit -m "feat: add cache service implementation"
git push origin feature/ma-branche
```

**Règles des commits :**
```bash
feat:     nouvelle fonctionnalité
fix:      correction de bug
docs:     documentation
test:     tests
refactor: refactoring
chore:    taches diverses

# Bon :
feat: add cache service with Redis

# Mauvais :
updates
changed some stuff
fix bug
```

### FIN DE JOURNÉE (17h00)

**1. Dernier push**
```bash
git add .
git commit -m "feat: completed xyz task"
git push origin feature/ma-branche
```

**2. Poster votre rapport sur Slack**
```
Aujourd'hui j'ai terminé :
✅ Implémenté HuggingFaceProvider
✅ Ajouté tests pour le provider
✅ Documenté le code

Prochaines étapes :
- Implémenter le cache Redis
- Ajouter détection de langue
- Tests d'intégration API

Demain je commence à 9h.
```

---

## 🧪 TESTER VOTRE CODE

### Lancer les Tests

```bash
# Avec venv activé
pytest

# Avec détails
pytest -v

# Avec couverture
pytest --cov=app --cov-report=html
```

### Tests API Manuels

```bash
# 1. Lancer le service
uvicorn app.main:app --reload

# 2. Dans un autre terminal, tester les endpoints

# Test health check
curl http://localhost:8001/api/v1/health

# Test lister les modèles
curl http://localhost:8001/api/v1/models

# Test génération de texte
curl -X POST http://localhost:8001/api/v1/generate/text \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Génère un email marketing pour une vente de chaussures",
    "model": "phi-3-3.8b",
    "max_tokens": 100,
    "language": "fr"
  }'
```

---

## 🌳 WORKFLOW GIT - PAS À PAS

### Scénario 1 : Créer une Nouvelle Feature

```bash
# 1. Créer une branche (à partir de develop)
git checkout develop
git pull origin develop
git checkout -b feature/cache-service

# 2. Coder
# ... (plusieurs heures de travail)

# 3. Committer régulièrement
git add .
git commit -m "feat: add cache service with Redis"
git push origin feature/cache-service

# 4. Continuer à coder
git add .
git commit -m "feat: add cache hit/miss tracking"
git push origin feature/cache-service

# 5. Quand terminé, créer une Pull Request sur GitHub
# Aller sur https://github.com/belal-allala/ai-marketing-saas-services
# Cliquer sur "Compare & pull request"
# Base : develop
# Compare : feature/cache-service
# Remplir le template
# Demander un review au Lead Developer
```

### Scénario 2 : Corriger un Bug

```bash
# 1. Créer une branche de bugfix
git checkout develop
git checkout -b bugfix/fix-model-loading

# 2. Corriger le bug
# ... (coder la correction)

# 3. Committer
git add .
git commit -m "fix: resolve model loading timeout issue"
git push origin bugfix/fix-model-loading

# 4. Créer une PR
# Même processus que feature
```

---

## 📊 SUIVI DE PROJET

### Tickets à Suivre

**Sprint 1 (Semaines 1-2) :** Fondations
- [ ] #1 BaseLLMProvider interface (2 pts)
- [ ] #2 HuggingFaceProvider avec Phi-3 (5 pts)
- [ ] #3 Configuration centralisée (3 pts)
- [ ] #4 API endpoints de base (4 pts)
- [ ] #5 Tests unitaires (3 pts)

**Total :** 17 points

### Comment Suivre Vos Tickets

Créer un fichier `my-tickets.md` :

```markdown
# Mes Tickets - Intisar

## Sprint 1

### Ticket #1 : BaseLLMProvider Interface
- **Statut** : En cours
- **Temps estimé** : 4 heures
- **Commencé** : Jour 1
- **Terminé prévu** : Jour 2

### Ticket #2 : HuggingFaceProvider
- **Statut** : Pas commencé
- **Temps estimé** : 10 heures
- **Dépendances** : Ticket #1
```

---

## 🤔 QUESTIONS FRÉQUEMMENT POSÉES

### "Si je suis bloqué(e) ?"

**Immédiat :**
1. Poser la question sur Slack `#dev-ai`
2. Créer une issue GitHub avec le tag `question`
3. Ne rester pas bloqué plus de 2h

**Exemple de question :**
```
@intisar Je suis bloqué(e) sur l'implémentation du cache.

Problème : Je ne comprends pas comment utiliser Redis avec FastAPI.

Ce que j'ai essayé :
- Lire la documentation Redis
- Essayer redis-py

Ce dont j'ai besoin :
- Exemple de code pour FastAPI + Redis
- Explication de la stratégie de cache

Merci d'avance ! 🙏
```

### "Comment savoir si mon code est bon ?"

**Checklist :**
- ✅ Code suit les standards PEP 8
- ✅ Docstrings pour toutes les fonctions
- ✅ Tests unitaires qui passent
- ✅ Pas de warnings ou errors
- ✅ Documentation mise à jour

**Review Lead Developer :**
Toujours demander un review avant de merger une PR.

---

## 📞 SUPPORT & COMMUNICATION

### Canaux de Communication

**Slack :**
- `#dev-ai` - Discussions techniques quotidiennes
- `#general` - Annonces générales
- `#random` - Discussions non-work

**GitHub :**
- Issues pour bugs, questions, idées
- Pull Requests pour review de code

**Direct :**
- Lead Developer : [Nom et contact]
- Scrum Master (VOUS) : [Votre contact]

### Temps de Réponse

| Type | Temps |
|------|-------|
| Question technique Slack | < 4h |
| Bug critique bloquant | Immédiat |
| Code review PR | < 24h |
| Question non-urgente | < 48h |

---

## 🎉 PREMIÈRE LIVRAISON ATTENDUE

**Fin de Sprint 3 (6 semaines)**, vous aurez livré :

### Code
- ✅ Service FastAPI complet avec 4+ endpoints
- ✅ 1+ provider implémenté (HuggingFace)
- ✅ Cache Redis fonctionnel
- ✅ Support multilingue (7+ langues)
- ✅ Tests avec couverture > 70%

### Infrastructure
- ✅ Service déployé sur serveur de développement
- ✅ Monitoring basique (logs, métriques)
- ✅ Documentation complète

### Documentation
- ✅ README du service
- ✅ Documentation API (FastAPI docs)
- ✅ Guide pour ajouter des modèles
- ✅ Guide de déploiement

---

## 🚀 MAINTENANT, C'EST À VOUS !

**Votre objectif pour aujourd'hui :**

1. ✅ Installer les dépendances
2. ✅ Lancer le service localement
3. ✅ Tester les endpoints
4. ✅ Créer votre branche git
5. ✅ Faire votre premier commit

**Bonne chance Intisar !** 💪

L'équipe compte sur vous pour construire le cœur de la plateforme !

---

**Questions immédiates ?**

- **Slack** : #dev-ai
- **GitHub** : [Issues](https://github.com/belal-allala/ai-marketing-saas-services/issues)
- **Email** : lead-dev@example.com

---

**Version** : 1.0
**Date** : 27 Avril 2026
**Pour** : Intisar - AI/Python Developer
**De** : Scrum Master [Votre Nom]

**Au travail ! 🚀**
