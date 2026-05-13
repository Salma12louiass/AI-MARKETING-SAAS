# 📋 CAHIER DES CHARGES - SERVICE IA GÉNÉRATION DE TEXTE
## Pour Intisar - Développeuse IA/Python

---

## 🎯 MISSION

**Votre Responsabilité :** Développer et maintenir le **service de génération de texte par IA** pour la plateforme AI Marketing SaaS.

**Durée Initiale :** Sprint 1-3 (6 semaines)
**Repository :** https://github.com/belal-allala/ai-marketing-saas-services.git
**Service :** `services/text-gen/`

**Votre Objectif :** Construire un service flexible, performant et multilingue qui génère du contenu marketing en utilisant des modèles open source (Llama 3, Phi-3, Mistral) optimisés pour CPU.

---

## 🏗️ ARCHITECTURE DU SERVICE

### Stack Technologique

```
Python 3.11+         → Langage principal
FastAPI              → Framework API web
Transformers         → HuggingFace models
PyTorch              → Deep learning (CPU-optimisé)
BitsAndBytes         → Quantization 8-bit
Redis                → Cache distribué
Pydantic             → Validation de données
Pytest               → Tests unitaires
Docker               → Conteneurisation
```

### Design Patterns Implémentés

**1. Strategy Pattern** - Providers IA
```python
BaseLLMProvider (interface abstraite)
    ↓
HuggingFaceProvider (implémentation actuelle)
    ↓
OpenAIProvider (futur)
    ↓
GeminiProvider (futur)
```

**Pourquoi ?** Vous pouvez facilement permuter entre modèles ou ajouter des APIs hébergées sans modifier le code existant.

**2. Factory Pattern** - Chargement des Modèles
```python
ModelConfig → Charge les modèles selon config/models.yaml
            → Lazy loading (à la demande)
            → Model caching (max 2 en mémoire)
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
services/text-gen/
├── app/
│   ├── main.py                     → Entrée FastAPI
│   ├── api/
│   │   └── v1/endpoints.py         → 4 endpoints API
│   ├── models/
│   │   ├── requests.py             → Validation requêtes
│   │   └── responses.py            → Validation réponses
│   ├── providers/
│   │   ├── base.py                 → Interface BaseLLMProvider
│   │   └── huggingface_provider.py → Implémentation HuggingFace
│   ├── core/
│   │   ├── config.py               → Configuration centrale
│   │   ├── logging.py              → Logs structurés
│   │   └── exceptions.py           → Exceptions personnalisées
│   ├── services/                   → À créer
│   │   └── cache_service.py        → Service Redis
│   └── utils/                      → À créer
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
| `/api/v1/generate/text` | POST | Générer du texte marketing | ✅ Créé |
| `/api/v1/generate/chat` | POST | Chat conversationnel | ✅ Créé |

### 🔧 À Améliorer (Sprint 2-3)

**Optimisations à ajouter :**
- Cache Redis pour les réponses courantes
- Détection automatique de la langue
- Rate limiting (max 5 requêtes simultanées)
- Monitoring Prometheus (métriques)
- Fallback automatique entre modèles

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
- [ ] Vérifier http://localhost:8001/docs
- [ ] Tester le health check
- **Livrable :** Service fonctionnant localement

**#2 - Compréhension Architecture (3 points)**
- [ ] Lire `app/providers/base.py` - comprendre l'interface
- [ ] Lire `app/providers/huggingface_provider.py` - comprendre l'implémentation
- [ ] Lire `config/models.yaml` - comprendre la configuration
- [ ] Lire `GUIDE_POUR_INTISAR.md` - comprendre le workflow
- [ ] Expliquer au Lead Developer ce que vous avez compris
- **Livrable :** Questions claires sur l'architecture

**#3 - Tests HuggingFaceProvider (5 points)**
- [ ] Créer `tests/test_providers.py`
- [ ] Tester `initialize()` - chargement modèle
- [ ] Tester `generate()` - génération texte
- [ ] Tester `chat()` - conversationnel
- [ ] Tester `supports_model()` - validation modèles
- [ ] Tester `health_check()` - santé provider
- [ ] Vérifier que Phi-3 3.8B se charge correctement
- **Livrable :** Tests qui passent avec `pytest`

**#4 - Configuration Models (3 points)**
- [ ] Vérifier `config/models.yaml` complet
- [ ] Ajouter configuration pour Mistral 7B si manquante
- [ ] Tester la récupération des infos modèles
- [ ] Vérifier les fallbacks entre modèles
- [ ] Documenter les besoins mémoire/CPU
- **Livrable :** Configuration validée

**#5 - Tests API de Base (4 points)**
- [ ] Tester `/api/v1/health` avec curl
- [ ] Tester `/api/v1/models` avec curl
- [ ] Tester `/api/v1/generate/text` avec différents prompts
- [ ] Tester `/api/v1/generate/chat` avec conversations
- [ ] Créer `tests/test_api.py` avec tests endpoints
- **Livrable :** Tests API fonctionnels

**Total Sprint 1 : 17 points (2 semaines)**

---

### SPRINT 2 (Semaines 3-4) : Fonctionnalités Core
**Objectif :** Implémenter le cache et la détection de langue

#### Tickets Sprint 2

**#6 - Service Cache Redis (5 points)**
- [ ] Créer `app/services/cache_service.py`
- [ ] Implémenter `CacheService` class
- [ ] Méthode `get(key: str)` - récupérer du cache
- [ ] Méthode `set(key: str, value: dict, ttl: int)` - mettre en cache
- [ ] Méthode `delete(key: str)` - supprimer
- [ ] Méthode `clear_pattern(pattern: str)` - nettoyer par pattern
- [ ] Gérer les erreurs Redis
- [ ] Ajouter logs pour cache hits/miss
- **Livrable :** Cache service fonctionnel

**#7 - Intégration Cache dans API (4 points)**
- [ ] Modifier `endpoints.py` pour utiliser le cache
- [ ] Avant génération : vérifier si déjà en cache
- [ ] Après génération : stocker dans le cache (TTL 1h)
- [ ] Ajouter header `X-Cache-Hit: true/false` dans réponse
- [ ] Tests de cache hits/miss
- **Livrable :** Cache intégré aux endpoints

**#8 - Détection Automatique Langue (4 points)**
- [ ] Créer `app/utils/language_detector.py`
- [ ] Implémenter `detect_language(text: str) -> str`
- [ ] Supporter 7 langues : FR, EN, ES, DE, IT, PT, NL
- [ ] Utiliser `langdetect` ou modèle léger
- [ ] Modifier `endpoints.py` pour détecter `language="auto"`
- [ ] Tests de détection pour chaque langue
- **Livrable :** Détection langue automatique

**#9 - Prompts Multilingues (3 points)**
- [ ] Créer `app/prompts.py` avec templates
- [ ] Prompts système pour chaque langue
- [ ] Instructions de qualité marketing
- [ ] Adapter les prompts selon le type de contenu
- [ ] Tests qualité génération pour chaque langue
- **Livrable :** Prompts optimisés multilingues

**#10 - Tests Intégration Complets (4 points)**
- [ ] Créer `tests/test_integration.py`
- [ ] Test flux complet : génération + cache
- [ ] Test fallback entre modèles
- [ ] Test concurrence (5 requêtes simultanées)
- [ ] Test timeouts et erreurs
- [ ] Couverture tests > 70%
- **Livrable :** Tests intégration complets

**Total Sprint 2 : 20 points (2 semaines)**

---

### SPRINT 3 (Semaines 5-6) : Production Ready
**Objectisé :** Optimisations, monitoring et documentation

#### Tickets Sprint 3

**#11 - Optimisations CPU (4 points)**
- [ ] Vérifier quantization 8-bit fonctionnelle
- [ ] Optimiser le lazy loading
- [ ] Implémenter model caching (max 2 modèles)
- [ ] Ajouter timeout pour génération (30s max)
- [ ] Limiter concurrence à 5 requêtes
- [ ] Tests performance (temps de réponse)
- **Livrable :** Service optimisé CPU

**#12 - Monitoring Prometheus (4 points)**
- [ ] Ajouter `prometheus-fastapi-instrumentator`
- [ ] Métrique : `model_generation_latency_ms`
- [ ] Métrique : `model_tokens_generated`
- [ ] Métrique : `model_cache_hit_rate`
- [ ] Métrique : `model_fallbacks_total`
- [ ] Endpoint `/metrics` fonctionnel
- **Livrable :** Monitoring en place

**#13 - Gestion Erreurs Avancée (3 points)**
- [ ] Créer exceptions personnalisées
- [ ] Handler global des exceptions FastAPI
- [ ] Logs structurés pour erreurs
- [ ] Alerts pour erreurs récurrentes
- [ ] Tests des scénarios d'erreur
- **Livrable :** Gestion erreurs robuste

**#14 - Documentation Utilisateur (3 points)**
- [ ] Mettre à jour `README.md`
- [ ] Ajouter exemples d'utilisation pour chaque endpoint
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
- Service FastAPI complet avec 4 endpoints optimisés
- HuggingFaceProvider avec 3 modèles supportés
- Cache Redis fonctionnel avec hits/miss tracking
- Détection automatique de langue (7 langues)
- Tests avec couverture > 70%

**✅ Infrastructure**
- Service déployé sur serveur de développement
- Monitoring Prometheus avec métriques clés
- Docker containerisation fonctionnelle
- Gestion d'erreurs robuste

**✅ Documentation**
- README technique complet
- Documentation API (FastAPI docs)
- Guide déploiement
- Guide ajout de modèles

---

## 🔄 VOTRE ROUTINE QUOTIDIENNE

### MATIN (9h00)

**1. Pull les derniers changements**
```bash
cd "C:\Users\youcode\Desktop\conten gene\ai-marketing-saas\services\text-gen"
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
git commit -m "feat: implement cache service"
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
git commit -m "feat: complete cache service implementation"
git push origin feature/ma-branche
```

**Rapport sur Slack**
```
Aujourd'hui j'ai terminé :
✅ Cache service avec Redis
✅ Intégration cache dans API
✅ Tests cache hits/miss

Prochaines étapes :
- Détection langue automatique
- Prompts multilingues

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
git checkout -b feature/cache-service

# 3. Coder...
# (plusieurs commits possibles)

git add .
git commit -m "feat: add cache service base"
git push origin feature/cache-service

# 4. Continuer à coder
git add .
git commit -m "feat: add cache hit tracking"
git push origin feature/cache-service

# 5. Quand terminé, créer Pull Request sur GitHub
# Base : develop
# Compare : feature/cache-service
# Demander review au Lead Developer
```

### Pull Request Process

**1. Créer la PR sur GitHub**
- Aller sur : https://github.com/belal-allala/ai-marketing-saas-services
- Cliquer : "Compare & pull request"
- Base : `develop`
- Compare : `feature/xxx`
- Titre : `feat: Cache service with Redis`
- Description : Remplir le template

**2. Template PR**
```markdown
## Description
Ajout du service de cache Redis pour optimiser les performances.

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
[Ajouter screenshots]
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
cd services/text-gen
git log --author="Intisar" --since="yesterday" --oneline
```

**2. Vos Branches Actives**
```bash
# Voir vos branches en cours
git branch -a | grep feature
```

**3. Vos Pull Requests**
```bash
# Voir vos PRs ouverts
gh pr list --author Intisar
```

### Vos Tickets à Suivre

Créer un fichier `my-tickets.md` dans `services/text-gen/` :

```markdown
# Mes Tickets - Intisar

## Sprint 1 (Semaines 1-2)

### Ticket #1 : Installation & Configuration (2 pts)
- **Statut** : ✅ Complété
- **Terminé** : Jour 1
- **PR** : #1

### Ticket #2 : Compréhension Architecture (3 pts)
- **Statut** : 🔄 En cours
- **Temps estimé** : 6 heures
- **Dépendances** : Aucune

### Ticket #3 : Tests HuggingFaceProvider (5 pts)
- **Statut** : ⏳ Pas commencé
- **Temps estimé** : 10 heures
- **Dépendances** : Ticket #2

## Total Points Sprint 1 : 17 points
## Velocity : [À suivre]
```

---

## 🎨 BONNES PRATIQUES DE CODE

### Standards Python

**PEP 8**
```python
# ✅ BON
class CacheService:
    def __init__(self, redis_url: str):
        self.redis_url = redis_url

    async def get(self, key: str) -> Optional[dict]:
        """Retrieve value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None
        """
        pass

# ❌ MAUVAIS
class cache_service:
    def __init__(self,redis_url):
        self.r=redis_url
```

**Docstrings (Google style)**
```python
def generate_text(prompt: str, model: str, max_tokens: int = 500) -> GenerationResult:
    """Generate marketing text using AI model.

    Args:
        prompt: Input text prompt
        model: Model identifier (e.g., 'phi-3-3.8b')
        max_tokens: Maximum tokens to generate

    Returns:
        GenerationResult with text and metadata

    Raises:
        ModelNotSupportedError: If model not available
        GenerationTimeoutError: If generation times out
    """
    pass
```

### Tests

**Pytest avec fixtures**
```python
@pytest.fixture
async def cache_service():
    """Create cache service for testing."""
    service = CacheService(redis_url="redis://localhost:6379/1")
    await service.initialize()
    yield service
    await service.clear_all()

@pytest.mark.asyncio
async def test_cache_set_get(cache_service):
    """Test cache set and get operations."""
    await cache_service.set("test_key", {"value": "test"}, ttl=60)
    result = await cache_service.get("test_key")
    assert result == {"value": "test"}
```

### Logging

**Logs structurés**
```python
import logging

logger = logging.getLogger(__name__)

logger.info("Generating text", extra={
    "model": model,
    "prompt_length": len(prompt),
    "max_tokens": max_tokens
})

logger.error("Generation failed", extra={
    "model": model,
    "error": str(e),
    "prompt": prompt[:100]  # First 100 chars
})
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
@intisar Je suis bloquée sur l'implémentation du cache.

Problème : Je ne comprends pas comment gérer les erreurs Redis
lorsque Redis est indisponible.

Ce que j'ai essayé :
- Lu la documentation redis-py
- Essayer try/except autour des appels Redis
- Chercher des exemples dans d'autres projets

Ce dont j'ai besoin :
- Exemple de code pour FastAPI + Redis error handling
- Meilleure pratique : faut-il retry ou échouer immédiatement ?

Merci d'avance ! 🙏
```

### Bloqueurs Critiques

**Pour les bugs critiques bloquants :**
1. Appeler le Lead Developer directement
2. Créer une issue GitHub avec tag `critical`
3. Mentionner `@lead-dev` pour alerte immédiate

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
- Projects pour suivi des sprints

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
- ✅ Détection langue automatique
- ✅ Prompts multilingues optimisés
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
- Service FastAPI complet avec 4+ endpoints
- 1+ provider implémenté et testé
- Cache Redis fonctionnel
- Support multilingue (7+ langues)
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

1. **Commencer avec Phi-3 3.8B**
   - Plus rapide (2-3 sec vs 5-8 sec)
   - Plus léger (8GB RAM vs 16GB)
   - Suffisant pour marketing copy

2. **Activer le Cache**
   - Redis va considérablement accélérer
   - TTL de 1 heure pour les réponses courantes
   - Monitorer le cache hit rate

3. **Limiter la concurrence**
   - Max 5 requêtes simultanées
   - CPU a des limites
   - Queue les requêtes au-delà

### Multilingue

1. **Utiliser `language="auto"`**
   - Laisse le service détecter la langue
   - Plus flexible pour l'utilisateur

2. **Tester avec différents textes**
   - Vérifier la qualité pour chaque langue
   - Ajuster les prompts si nécessaire

### Git Best Practices

1. **Commits fréquents**
   - 2-3 fois par jour minimum
   - Messages clairs et descriptifs
   - Scrum Master suit vos commits

2. **Branches courtes**
   - Une branche par feature
   - Fusionner quand terminée
   - Ne pas accumuler trop de changements

3. **Demander du review**
   - PR avant de merger dans develop
   - Le Lead Developer review le code
   - Ne pas merger vous-même

---

## 🚀 MAINTENANT, À VOUS DE JOUER !

### Vos Premières Actions

1. **Lire ce cahier des charges complètement**
2. **Lire `GUIDE_POUR_INTISAR.md`** dans `services/text-gen/`
3. **Installer l'environnement**
   ```bash
   cd "C:\Users\youcode\Desktop\conten gene\ai-marketing-saas\services\text-gen"
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   ```

4. **Lancer le service**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
   ```

5. **Vérifier**
   - http://localhost:8001/docs
   - http://localhost:8001/api/v1/health
   - http://localhost:8001/api/v1/models

6. **Créer votre branche**
   ```bash
   git checkout -b feature/sprint1-ticket1-installation
   ```

7. **Commencer à coder !**

---

**Bonne chance Intisar !** 💪

L'équipe compte sur vous pour construire le cœur de la plateforme IA Marketing SaaS !

---

**Document créé par :** Senior Software Architect
**Pour :** Intisar - AI/Python Developer
**Scrum Master :** [Votre Nom]
**Date :** 27 Avril 2026
**Version** : 1.0.0

**Au travail ! 🚀**
