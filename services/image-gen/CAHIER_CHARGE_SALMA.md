# 📋 CAHIER DES CHARGES - SERVICE IA GÉNÉRATION D'IMAGES
## Pour Salma - Développeuse IA/Python

---

## 🎯 MISSION

**Votre Responsabilité :** Développer et maintenir le **service de génération d'images par IA** pour la plateforme AI Marketing SaaS.

**Durée Initiale :** Sprint 1-3 (6 semaines)
**Repository :** https://github.com/belal-allala/ai-marketing-saas-services.git
**Service :** `services/image-gen/`

**Votre Objectif :** Construire un service flexible, performant et multilingue qui génère des visuels marketing en utilisant des modèles open source (Stable Diffusion, SDXL, DeepFloyd IF) optimisés pour CPU.

---

## 🏗️ ARCHITECTURE DU SERVICE

### Stack Technologique

```
Python 3.11+         → Langage principal
FastAPI              → Framework API web
Diffusers            → HuggingFace diffusion models
PyTorch              → Deep learning (CPU-optimisé)
Stable Diffusion     → Modèles de génération
Pillow               → Traitement d'images
Redis                → Cache distribué
Pydantic             → Validation de données
Pytest               → Tests unitaires
Docker               → Conteneurisation
```

### Design Patterns Implémentés

**1. Strategy Pattern** - Providers IA
```python
BaseImageProvider (interface abstraite)
    ↓
HuggingFaceProvider (implémentation actuelle)
    ↓
OpenAIProvider (futur - DALL-E)
    ↓
StabilityProvider (futur - Stability AI)
```

**Pourquoi ?** Vous pouvez facilement permuter entre modèles ou ajouter des APIs hébergées sans modifier le code existant.

**2. Factory Pattern** - Chargement des Modèles
```python
ModelConfig → Charge les modèles selon config/models.yaml
            → Lazy loading (à la demande)
            → Model caching (max 1 modèle en mémoire)
```

**3. Repository Pattern** - Cache Redis
```python
CacheService
    → get(key)      → Récupère du cache
    → set(key, val) → Met en cache
    → delete(key)   → Supprime
```

### Structure du Code

```
services/image-gen/
├── app/
│   ├── main.py                     → Entrée FastAPI
│   ├── api/
│   │   └── v1/endpoints.py         → 3 endpoints API
│   ├── models/
│   │   ├── requests.py             → Validation requêtes
│   │   └── responses.py            → Validation réponses
│   ├── providers/
│   │   ├── base.py                 → Interface BaseImageProvider
│   │   └── huggingface_provider.py → Implémentation HuggingFace
│   ├── core/
│   │   ├── config.py               → Configuration centrale
│   │   ├── logging.py              → Logs structurés
│   │   └── exceptions.py           → Exceptions personnalisées
│   ├── services/                   → À créer
│   │   ├── cache_service.py        → Service Redis
│   │   └── image_storage.py        → Stockage images
│   └── utils/                      → À créer
│       ├── prompt_enhancer.py      → Amélioration prompts
│       └── language_detector.py    → Détection langue
│
├── config/
│   └── models.yaml                 → Configuration modèles
│
├── tests/
│   ├── test_providers.py           → Tests providers
│   ├── test_cache_service.py       → Tests cache
│   └── test_api.py                 → Tests endpoints
│
├── requirements.txt                → Dépendances Python
├── Dockerfile                      → Docker CPU-optimisé
├── docker-compose.yml              → Services (app + redis)
├── .env.example                    → Template configuration
└── README.md                       → Documentation technique
```

---

## 📡 API ENDPOINTS À IMPLÉMENTER

### ✅ Déjà Créés (Sprint 1)

| Endpoint | Méthode | Description | Statut |
|----------|--------|-------------|--------|
| `/api/v1/health` | GET | Vérifier la santé du service | ✅ Créé |
| `/api/v1/models` | GET | Lister les modèles disponibles | ✅ Créé |
| `/api/v1/generate/image` | POST | Générer une image | ✅ Créé |
| `/api/v1/generate/image/edit` | POST | Éditer une image | ✅ Créé (non implémenté) |

### 🔧 À Améliorer (Sprint 2-3)

**Optimisations à ajouter :**
- Cache Redis pour les images générées
- Amélioration automatique des prompts multilingues
- Rate limiting (max 3 requêtes simultanées pour images)
- Monitoring Prometheus (métriques)
- Stockage persistant des images générées

---

## 🎨 TÂCHES PAR SPRINT

### SPRINT 1 (Semaines 1-2) : Fondations
**Objectif :** Installer, tester et comprendre l'architecture existante

#### Tickets Sprint 1

**#1 - Installation & Configuration (2 points)**
- [ ] Créer environnement virtuel Python
- [ ] Installer les dépendances (`pip install -r requirements.txt`)
- [ ] Copier `.env.example` vers `.env`
- [ ] Lancer le service localement : `uvicorn app.main:app --reload`
- [ ] Vérifier http://localhost:8002/docs
- [ ] Tester le health check
- **Livrable :** Service fonctionnant localement

**#2 - Compréhension Architecture (3 points)**
- [ ] Lire `app/providers/base.py` - comprendre l'interface
- [ ] Lire `app/providers/huggingface_provider.py` - comprendre l'implémentation
- [ ] Lire `config/models.yaml` - comprendre la configuration
- [ ] Comprendre les tailles d'image supportées
- [ ] Expliquer au Lead Developer ce que vous avez compris
- **Livrable :** Questions claires sur l'architecture

**#3 - Tests HuggingFaceProvider (5 points)**
- [ ] Créer `tests/test_providers.py`
- [ ] Tester `initialize()` - chargement modèle
- [ ] Tester `generate()` - génération d'image
- [ ] Tester différentes tailles (512x512, 768x768)
- [ ] Tester `supports_model()` - validation modèles
- [ ] Tester `health_check()` - santé provider
- [ ] Vérifier que SD 1.5 se charge correctement
- **Livrable :** Tests qui passent avec `pytest`

**#4 - Configuration Models (3 points)**
- [ ] Vérifier `config/models.yaml` complet
- [ ] Ajouter configuration pour SDXL si manquante
- [ ] Tester la récupération des infos modèles
- [ ] Vérifier les fallbacks entre modèles
- [ ] Documenter les besoins mémoire/CPU par modèle
- **Livrable :** Configuration validée

**#5 - Tests API de Base (4 points)**
- [ ] Tester `/api/v1/health` avec curl
- [ ] Tester `/api/v1/models` avec curl
- [ ] Tester `/api/v1/generate/image` avec différents prompts
- [ ] Vérifier le format base64 des images
- [ ] Créer `tests/test_api.py` avec tests endpoints
- **Livrable :** Tests API fonctionnels

**Total Sprint 1 : 17 points (2 semaines)**

---

### SPRINT 2 (Semaines 3-4) : Fonctionnalités Core
**Objectif :** Implémenter le cache et l'amélioration de prompts

#### Tickets Sprint 2

**#6 - Service Cache Redis (5 points)**
- [ ] Créer `app/services/cache_service.py`
- [ ] Implémenter `CacheService` class
- [ ] Méthode `get(key: str)` - récupérer du cache
- [ ] Méthode `set(key: str, value: dict, ttl: int)` - mettre en cache
- [ ] Méthode `delete(key: str)` - supprimer
- [ ] Stocker les images générées en cache (base64)
- [ ] Gérer les erreurs Redis
- [ ] Ajouter logs pour cache hits/miss
- **Livrable :** Cache service fonctionnel

**#7 - Intégration Cache dans API (4 points)**
- [ ] Modifier `endpoints.py` pour utiliser le cache
- [ ] Avant génération : vérifier si déjà en cache
- [ ] Après génération : stocker dans le cache (TTL 24h)
- [ ] Ajouter header `X-Cache-Hit: true/false` dans réponse
- [ ] Tests de cache hits/miss
- **Livrable :** Cache intégré aux endpoints

**#8 - Amélioration Prompts Multilingues (5 points)**
- [ ] Créer `app/utils/prompt_enhancer.py`
- [ ] Implémenter `enhance_prompt(prompt: str, language: str)`
- [ ] Ajouter des préfixes marketing pour chaque langue
- [ ] Ajouter des mots-clés de qualité
- [ ] Ex: "professional lighting, 8k, high quality"
- [ ] Modifier `endpoints.py` pour utiliser l'amélioration
- [ ] Tests qualité génération avec/sans amélioration
- **Livrable :** Prompts optimisés multilingues

**#9 - Stockage Images Générées (3 points)**
- [ ] Créer `app/services/image_storage.py`
- [ ] Sauvegarder les images dans `generated_images/`
- [ ] Nom de fichier : `img_{timestamp}_{seed}.png`
- [ ] Implémenter cleanup automatique (images > 7 jours)
- [ ] Tests de sauvegarde et cleanup
- **Livrable :** Stockage persistant fonctionnel

**#10 - Tests Intégration Complets (3 points)**
- [ ] Créer `tests/test_integration.py`
- [ ] Test flux complet : génération + cache + stockage
- [ ] Test fallback entre modèles
- [ ] Test concurrence (3 requêtes simultanées)
- [ ] Test timeouts et erreurs
- [ ] Couverture tests > 70%
- **Livrable :** Tests intégration complets

**Total Sprint 2 : 20 points (2 semaines)**

---

### SPRINT 3 (Semaines 5-6) : Production Ready
**Objectisé :** Optimisations, monitoring et documentation

#### Tickets Sprint 3

**#11 - Optimisations CPU (4 points)**
- [ ] Vérifier attention slicing fonctionnelle
- [ ] Optimiser le lazy loading
- [ ] Implémenter model caching (max 1 modèle)
- [ ] Ajouter timeout pour génération (120s max)
- [ ] Limiter concurrence à 3 requêtes
- [ ] Tests performance (temps de génération)
- **Livrable :** Service optimisé CPU

**#12 - Monitoring Prometheus (4 points)**
- [ ] Ajouter `prometheus-fastapi-instrumentator`
- [ ] Métrique : `image_generation_latency_ms`
- [ ] Métrique : `image_steps_total`
- [ ] Métrique : `image_cache_hit_rate`
- [ ] Métrique : `image_generations_total` (par modèle)
- [ ] Endpoint `/metrics` fonctionnel
- **Livrable :** Monitoring en place

**#13 - Gestion Erreurs Avancée (3 points)**
- [ ] Créer exceptions personnalisées détaillées
- [ ] Handler global des exceptions FastAPI
- [ ] Logs structurés pour erreurs
- [ ] Alerts pour erreurs récurrentes
- [ ] Tests des scénarios d'erreur
- **Livrable :** Gestion erreurs robuste

**#14 - Documentation Utilisateur (3 points)**
- [ ] Mettre à jour `README.md`
- [ ] Ajouter exemples de prompts pour chaque cas d'usage
- [ ] Documenter les codes d'erreur
- [ ] Guide de déploiement avec Docker
- [ ] Guide pour ajouter un nouveau modèle
- **Livrable :** Documentation complète

**#15 - Déploiement Dev Server (3 points)**
- [ ] Préparer Docker Compose pour dev
- [ ] Déployer sur serveur de développement
- [ ] Vérifier health check en production
- [ ] Tests smoke sur tous les endpoints
- [ ] Documenter le déploiement
- **Livrable :** Service déployé sur dev

**Total Sprint 3 : 17 points (2 semaines)**

---

## 🎯 OBJECTIFS FINAUX

### Fin de Sprint 3, vous aurez livré :

**✅ Code Fonctionnel**
- Service FastAPI complet avec 3 endpoints optimisés
- HuggingFaceProvider avec 4 modèles supportés
- Cache Redis fonctionnel avec hits/miss tracking
- Amélioration automatique des prompts multilingues
- Tests avec couverture > 70%

**✅ Infrastructure**
- Service déployé sur serveur de développement
- Monitoring Prometheus avec métriques clés
- Docker containerisation fonctionnelle
- Gestion d'erreurs robuste

**✅ Documentation**
- README du service
- Documentation API (FastAPI docs)
- Guide pour ajouter des modèles
- Guide de déploiement

---

## 🔄 VOTRE ROUTINE QUOTIDIENNE

### MATIN (9h00)

**1. Pull les derniers changements**
```bash
cd services/image-gen
git fetch origin
git checkout develop
git pull origin develop

# Si vous avez une branche feature
git checkout feature/votre-branche
git merge develop
```

**2. Daily Standup sur Slack `#dev-ai`**

```
Hier j'ai : [ce que vous avez fait]
Aujourd'hui je vais : [ce que vous allez faire]
Blockers : [ce qui vous bloque]
```

**3. Commencer à coder**
```bash
# S'assurer d'être sur votre branche
git branch  # Doit montrer feature/xxx

# Si non, créer une nouvelle branche
git checkout -b feature/ticket-nom
```

### PENDANT LA JOURNÉE

**Committer régulièrement (2-3 fois par jour minimum)**

```bash
# Faire des changements...
git add .
git commit -m "feat: implement cache service for images"
git push origin feature/ma-branche
```

**Règles des commits :**
```
feat:     nouvelle fonctionnalité
fix:      correction de bug
docs:     documentation
test:     tests
refactor: refactoring
chore:    taches diverses
```

### FIN DE JOURNÉE (17h00)

**Dernier push**
```bash
git add .
git commit -m "feat: complete image cache implementation"
git push origin feature/ma-branche
```

**Rapport sur Slack**
```
Aujourd'hui j'ai terminé :
✅ Cache service Redis pour images
✅ Intégration cache dans API
✅ Tests cache hits/miss

Prochaines étapes :
- Amélioration prompts multilingues
- Stockage persistant images

Demain je commence à 9h.
```

---

## 🌳 WORKFLOW GIT DÉTAILLÉ

### Branches

```
main (protégée, push direct interdit)
  ↑
  merge
  ↑
develop (branche de développement)
  ↑
  merge (après review)
  ↑
feature/xxx (vos branches de travail)
```

### Créer une Feature Branch

```bash
# 1. À partir de develop
git checkout develop
git pull origin develop

# 2. Créer votre branche
git checkout -b feature/image-cache-service

# 3. Coder...
# (plusieurs commits possibles)

git add .
git commit -m "feat: add cache service base"
git push origin feature/image-cache-service

# 4. Continuer à coder
git add .
git commit -m "feat: add cache hit tracking for images"
git push origin feature/image-cache-service

# 5. Quand terminé, créer Pull Request sur GitHub
# Base : develop
# Compare : feature/image-cache-service
# Demander review au Lead Developer
```

### Pull Request Process

**1. Créer la PR sur GitHub**
- Aller sur : https://github.com/belal-allala/ai-marketing-saas-services
- Cliquer : "Compare & pull request"
- Base : `develop`
- Compare : `feature/xxx`
- Titre : `feat: Image cache service with Redis`
- Description : Remplir le template

**2. Template PR**
```markdown
## Description
Ajout du service de cache Redis pour optimiser les performances de génération d'images.

## Changements
- CacheService class avec get/set/delete
- Intégration dans endpoints API
- Tracking cache hits/miss
- Tests unitaires

## Tests
- [x] Tests unitaires passent
- [x] Tests integration passent
- [x] Testé manuellement

## Tickets
Closes #6

## Screenshots (si applicable)
[Ajouter screenshots d'exemples]
```

**3. Attendre le Review**
- Lead Developer review votre code
- Commentaires demandant des changements
- Faire les changements sur votre branche
- Pusher à nouveau
- Répondre aux commentaires

**4. Merge après Approval**
- Ne JAMAIS merger vous-même dans develop
- Attendre que le Lead Developer approve
- Le Lead Developer fera le merge
- La branche feature sera supprimée après merge

---

## 📊 SUIVI DE VOTRE TRAVAIL

### Comment le Scrum Master vous suit

**1. Vos Commits Quotidiens**
```bash
# Le Scrum Master lance chaque jour
cd services/image-gen
git log --author="Salma" --since="yesterday" --oneline
```

**2. Vos Branches Actives**
```bash
# Voir vos branches en cours
git branch -a | grep feature
```

**3. Vos Pull Requests**
```bash
# Voir vos PRs ouverts
gh pr list --author Salma
```

### Vos Tickets à Suivre

Créer un fichier `my-tickets.md` dans `services/image-gen/` :

```markdown
# Mes Tickets - Salma (Image Gen)

## Sprint 1 (Semaines 1-2)

### Ticket #1 : Installation & Configuration (2 pts)
- **Statut** : ✅ Complété
- **Terminé** : Jour 1
- **PR** : #1

### Ticket #2 : Compréhension Architecture (3 pts)
- **Statut** : 🔄 En cours
- **Temps estimé** : 6 heures
- **Dépendances** : Aucune

## Total Points Sprint 1 : 17 points
## Velocity : [À suivre]
```

---

## 🎨 BONNES PRATIQUES DE CODE

### Standards Python

**PEP 8**
```python
# ✅ BON
class ImageStorageService:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir

    async def save_image(self, image_data: bytes, filename: str) -> str:
        """Save image to disk.

        Args:
            image_data: Image bytes
            filename: Output filename

        Returns:
            Full path to saved image
        """
        pass
```

### Tests

**Pytest avec fixtures**
```python
@pytest.fixture
async def cache_service():
    """Create cache service for testing."""
    service = CacheService(redis_url="redis://localhost:6379/2")
    await service.initialize()
    yield service
    await service.clear_all()

@pytest.mark.asyncio
async def test_cache_image(cache_service):
    """Test caching generated images."""
    image_data = b"fake_image_bytes"
    await cache_service.set("test_img", {"data": image_data}, ttl=60)
    result = await cache_service.get("test_img")
    assert result["data"] == image_data
```

---

## 🚨 GESTION DES BLOQUEURS

### Si bloqué plus de 2h

**Immédiat :**
1. Poser la question sur Slack `#dev-ai`
2. Créer une issue GitHub avec tag `help-needed`
3. Ne pas rester bloqué plus de 2h

**Exemple de question :**
```
@salma Je suis bloquée sur l'amélioration des prompts.

Problème : Je ne sais pas comment ajouter des mots-clés de qualité
automatiquement selon la langue détectée.

Ce que j'ai essayé :
- Lu la documentation de langdetect
- Cherché des exemples de prompt engineering
- Essayer d'ajouter des suffixes fixes

Ce dont j'ai besoin :
- Exemple de code pour améliorer prompts multilingues
- Stratégie pour les mots-clés marketing

Merci d'avance ! 🙏
```

---

## 📞 SUPPORT & COMMUNICATION

### Canaux de Communication

**Slack :**
- `#dev-ai` - Discussions techniques quotidiennes
- `#general` - Annonces générales

**GitHub :**
- Issues pour bugs, questions, idées
- Pull Requests pour review de code

**Direct :**
- Lead Developer : [Nom à définir]
- Scrum Master : [Votre Nom]

### Temps de Réponse Attendus

| Type | Temps |
|------|-------|
| Question technique Slack | < 4h |
| Bug critique bloquant | Immédiat |
| Code review PR | < 24h |
| Question non-urgente | < 48h |

---

## 🎯 CRITÈRES DE SUCCÈS

### Sprint 1 (Semaines 1-2)
- ✅ Service fonctionnant localement
- ✅ Tests unitaires passent
- ✅ Architecture comprise et expliquée
- ✅ Au moins 3 PRs mergées dans develop

### Sprint 2 (Semaines 3-4)
- ✅ Cache Redis intégré et fonctionnel
- ✅ Amélioration prompts multilingues
- ✅ Stockage persistant des images
- ✅ Couverture tests > 70%
- ✅ Au moins 5 PRs mergées

### Sprint 3 (Semaines 5-6)
- ✅ Service déployé sur dev
- ✅ Monitoring en place
- ✅ Documentation complète
- ✅ Performance optimisée (CPU)
- ✅ Au moins 4 PRs mergées

---

## 🎉 LIVRABLES FINAUX

### Code
- Service FastAPI complet avec 3+ endpoints
- 1+ provider implémenté et testé (HuggingFace)
- Cache Redis fonctionnel
- Amélioration automatique des prompts
- Tests avec couverture > 70%

### Infrastructure
- Service déployé sur serveur de développement
- Monitoring basique (Prometheus)
- Docker containerisation

### Documentation
- README du service
- Documentation API (FastAPI docs)
- Guide pour ajouter des modèles
- Guide de déploiement

---

## 💡 CONSEILS POUR RÉUSSIR

### Performance CPU-Only

1. **Commencer avec Stable Diffusion 1.5**
   - Plus rapide (3-8 sec vs 10-20 sec)
   - Plus léger (8GB RAM vs 16GB)
   - Suffisant pour marketing visuals

2. **Activer le Cache**
   - Redis va considérablement accélérer
   - TTL de 24h pour les images
   - Monitorer le cache hit rate

3. **Limiter la concurrence**
   - Max 3 requêtes simultanées (vs 5 pour text)
   - Les images prennent plus de temps CPU
   - Queue les requêtes au-delà

### Prompts Multilingues

1. **Utiliser `language="auto"`**
   - Laisse le service détecter la langue
   - Plus flexible pour l'utilisateur

2. **Améliorer les prompts**
   - Ajouter "professional lighting, high quality"
   - Adapter selon la langue
   - Ex: FR → "éclairage professionnel, haute qualité"

### Git Best Practices

1. **Commits fréquents**
   - 2-3 fois par jour minimum
   - Messages clairs et descriptifs
   - Scrum Master suit vos commits

2. **Branches courtes**
   - Une branche par feature
   - Fusionner quand terminée

3. **Demander du review**
   - PR avant de merger dans develop
   - Ne pas merger vous-même

---

## 🚀 MAINTENANT, À VOUS DE JOUER !

### Vos Premières Actions

1. **Lire ce cahier des charges complètement**
2. **Lire `README.md`** dans `services/image-gen/`
3. **Installer l'environnement**
   ```bash
   cd services/image-gen
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   ```

4. **Lancer le service**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
   ```

5. **Vérifier**
   - http://localhost:8002/docs
   - http://localhost:8002/api/v1/health
   - http://localhost:8002/api/v1/models

6. **Créer votre branche**
   ```bash
   git checkout -b feature/sprint1-ticket1-installation
   ```

7. **Commencer à coder !**

---

**Bonne chance Salma !** 💪

L'équipe compte sur vous pour construire le service de génération d'images de la plateforme !

---

**Document créé par :** Senior Software Architect
**Pour :** Salma - AI/Python Developer
**Scrum Master :** [Votre Nom]
**Date :** 27 Avril 2026
**Version** : 1.0.0

**Au travail ! 🚀**
