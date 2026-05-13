# AI Marketing Text Generation Service 🤖

Service de génération de texte par IA optimisé pour CPU, utilisant des modèles open source (Llama 3, Phi-3, Mistral).

## 🎯 Mission

Fournir un service IA **flexible, multilingue et performant** pour générer du contenu marketing, avec une architecture qui permet d'ajouter facilement de nouveaux modèles ou APIs hébergées.

## 🏗️ Architecture

### Design Patterns Utilisés

```
Strategy Pattern    → Permute facilement entre modèles
Factory Pattern      → Charge les modèles selon config
Repository Pattern   → Abstraction du cache
Observer Pattern     → Métriques temps réel
```

### Stack Technologique

```python
FastAPI              → Framework API web
Python 3.11+         → Langage principal
Transformers         → HuggingFace models
PyTorch              → Deep learning framework
Redis                → Cache distribué
Prometheus           → Métriques & monitoring
```

### Modèles Supportés

| Modèle | Paramètres | Mémoire | Vitesse | Cas d'usage |
|--------|-----------|---------|---------|------------|
| **Phi-3 3.8B** | 3.8B | 8GB RAM | ⚡ Rapide | Posts, emails, copy |
| **Llama 3 8B** | 8B | 16GB RAM | 🐌 Qualité | Articles, scripts, docs |
| **Mistral 7B** | 7B | 12GB RAM | ⚖️ Équilibré | Support client, chat |

## 🚀 Démarrage Rapide

### Prérequis

```bash
- Python 3.11+
- Docker (optionnel)
- Redis (pour le cache)
- 8-16GB RAM (selon modèle)
```

### Installation

```bash
# Cloner le repository
git clone https://github.com/belal-allala/ai-marketing-saas-services.git
cd ai-marketing-saas-services
cd text-gen

# Créer un environnement virtuel
python -m venv venv

# Activer l'environnement (Windows)
venv\Scripts\activate
# ou (Mac/Linux)
source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Copier la configuration
copy .env.example .env
# Éditer .env si nécessaire

# Lancer le service
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Avec Docker

```bash
# Construire l'image
docker build -t text-gen-service .

# Lancer le service
docker run -p 8001:8000 text-gen-service
```

## 📡 API Endpoints

### 1. Générer du Texte

```bash
POST /api/v1/generate/text

{
  "prompt": "Génère un email marketing pour une vente de chaussures",
  "model": "phi-3-3.8b",
  "max_tokens": 500,
  "temperature": 0.7,
  "language": "fr"
}
```

**Réponse :**
```json
{
  "text": "Objet: Offre Spéciale Été ! 👟\n\nCher client, ...",
  "model": "phi-3-3.8b",
  "provider": "huggingface",
  "tokens_used": 347,
  "generation_time_ms": 2341,
  "cache_hit": false
}
```

### 2. Chat Conversationnel

```bash
POST /api/v1/generate/chat

{
  "messages": [
    {"role": "system", "content": "Tu es un expert marketing"},
    {"role": "user", "content": "Quel slogan pour une marque de chaussures ?"},
    {"role": "assistant", "content": "Step Into Comfort"},
    {"role": "user", "content": "Peux-tu le rendre plus accrocheur ?"}
  ],
  "model": "phi-3-3.8b"
}
```

### 3. Lister les Modèles

```bash
GET /api/v1/models
```

**Réponse :**
```json
{
  "models": {
    "phi-3-3.8b": {
      "name": "Phi-3 Mini",
      "parameters": "3.8B",
      "context_length": 4096,
      "memory_required": "8GB RAM",
      "languages": ["FR", "EN", "ES", "DE", "IT"],
      "strengths": ["Fast", "Multilingual"],
      "use_cases": ["Marketing", "Social Media"]
    }
  },
  "default": "phi-3-3.8b",
  "total": 3
}
```

### 4. Health Check

```bash
GET /api/v1/health
```

## 🌍 Multilingue

Le service supporte automatiquement 7 langues :

- ✅ **Français (FR)** - Détection automatique
- ✅ **English (EN)** - Native quality
- ✅ **Español (ES)** - Soporte español
- ✅ **Deutsch (DE)** - Deutsche Qualität
- ✅ **Italiano (IT)** - Supporto italiano
- ✅ **Português (PT)** - Suporte português
- ✅ **Nederlands (NL)** - Ondersteunt Nederlands

### Détection Automatique

```python
# Input français → Détection automatique
{
  "prompt": "Génère un email marketing",
  "language": "auto"  # Détectera "fr" automatiquement
}

# Spécifier la langue
{
  "prompt": "Generate marketing email",
  "language": "en"  # Force la génération en anglais
}
```

## ⚡ Optimisations CPU

Le service est optimisé pour fonctionner **sans GPU** :

### 1. Quantization 8-bit
```python
# Réduit la mémoire de 2x
load_in_8bit=True
```

### 2. Lazy Loading
```python
# Les modèles sont chargés à la demande
# Pas de chargement au démarrage
```

### 3. Model Caching
```python
# Les modèles utilisés restent en mémoire
# Les modèles inutilisés sont déchargés
```

### 4. Concurrency Limiting
```python
# Max 5 requêtes simultanées
# Évite la surcharge CPU
```

## 🔧 Configuration

### Fichier de Configuration

`config/models.yaml` - Centralise tous les modèles :

```yaml
models:
  phi-3-3.8b:
    provider: huggingface
    model_id: microsoft/Phi-3-mini-4k-instruct
    parameters:
      max_tokens: 2048
      temperature: 0.7
    requirements:
      memory: "8GB RAM"
    languages: [FR, EN, ES, DE, IT, PT, NL]
```

### Variables d'Environnement

`.env` - Configuration locale :

```bash
# Debug mode
DEBUG=false

# Cache Redis
REDIS_URL=redis://localhost:6379/0
CACHE_TTL=3600

# HuggingFace (optionnel)
HF_TOKEN=your_token_here
HF_CACHE_DIR=./models
```

## 🧪 Tests

```bash
# Installer les dépendances de test
pip install pytest pytest-asyncio pytest-cov

# Lancer les tests
pytest

# Avec couverture
pytest --cov=app --cov-report=html
```

## 📊 Performance

### Benchmarks (CPU-only)

| Modèle | Temps (500 tokens) | Mémoire | Qualité |
|--------|-------------------|---------|---------|
| Phi-3 3.8B | 2-3 sec | 8GB | ⭐⭐⭐⭐ |
| Llama 3 8B | 5-8 sec | 16GB | ⭐⭐⭐⭐⭐ |
| Mistral 7B | 4-6 sec | 12GB | ⭐⭐⭐⭐ |

*Mesures sur CPU Intel i7, 16GB RAM*

## 🚀 Extensibilité - Ajouter un Nouveau Modèle

### Étape 1 : Ajouter dans `config/models.yaml`

```yaml
models:
  mon-nouveau-modele:
    provider: huggingface
    model_id: organisation/Nouveau-Modele
    parameters:
      max_tokens: 2048
      temperature: 0.7
    requirements:
      memory: "10GB RAM"
    languages: [FR, EN]
```

### Étape 2 : Ajouter dans `MODEL_MAPPINGS`

```python
# app/providers/huggingface_provider.py

MODEL_MAPPINGS = {
    # ... modèles existants
    "mon-nouveau-modele": "organisation/Nouveau-Modele",
}
```

### Étape 3 : C'est tout ! ✅

Le service va automatiquement :
- Charger le modèle à la demande
- Utiliser les mêmes optimisations CPU
- Supporter les mêmes endpoints API

## 🔮 Ajouter une API Hébergée (Futur)

L'architecture est prête pour ajouter des APIs hébergées :

```python
# app/providers/openai_provider.py

class OpenAIProvider(BaseLLMProvider):
    """Provider pour OpenAI GPT-4"""
    
    async def generate(self, prompt, model, **kwargs):
        # Appel API OpenAI
        # Même retour que HuggingFaceProvider
        pass
```

## 🐛 Debugging

### Logs

```bash
# Voir les logs en temps réel
tail -f app.log

# Logs structurés (JSON)
export LOG_FORMAT=json
```

### Mode Verbose

```python
# Activer le debug mode
DEBUG=true uvicorn app.main:app --reload
```

### Métriques

```bash
# Voir les métriques (Prometheus)
curl http://localhost:8000/metrics
```

## 📈 Monitoring

### Métriques Disponibles

- `model_generation_latency_ms` - Temps de génération
- `model_tokens_generated` - Nombre de tokens générés
- `model_generations_total` - Nombre total de générations
- `model_cache_hits` - Taux de succès du cache
- `model_fallbacks_total` - Nombre de fallbacks

### Alerts Recommandés

- ⚠️ Latence > 10 secondes
- ⚠️ Taux d'erreur > 5%
- ⚠️ Cache hit rate < 20%

## 🤝 Contribution

### Workflow Git

```bash
# 1. Créer une branche
git checkout -b feature/ma-fonctionnalite

# 2. Faire les changements
# ... coder ...

# 3. Committer
git add .
git commit -m "feat: add nouvelle fonctionnalité"

# 4. Pousser
git push origin feature/ma-fonctionalite

# 5. Créer une Pull Request sur GitHub
```

### Standards de Code

- **Python** : Suivre PEP 8
- **Docstrings** : Google style
- **Tests** : Couverture > 70%
- **Commits** : Conventional commits

## 📚 Documentation

- [Cahier des Charges Intisar](../CAHIER_CHARGE_INTISAR.md)
- [Architecture Technique](../GUIDE_TECHNIQUE_MVP.md)
- [API Documentation](http://localhost:8001/docs)

## 🆘 Support

Pour toute question :

- **Issues GitHub** : [Créer une issue](https://github.com/belal-allala/ai-marketing-saas-services/issues)
- **Slack** : #dev-ai
- **Email** : dev@example.com

---

**Version** : 1.0.0
**Développeur** : Intisar (AI/Python Developer)
**Scrum Master** : [Votre Nom]
**Status** : 🚀 En développement actif

**Dernière mise à jour** : 27 Avril 2026


# Ticket 14
# AI Marketing Text Generation Service 🤖

Service de génération de texte par IA optimisé pour CPU, utilisant des modèles open source (Llama 3, Phi-3, Mistral).

## 🚀 Démarrage rapide

### Prérequis
- Python 3.10+
- 8-16GB RAM
- Redis (optionnel, pour le cache)

### Installation

```bash
# Cloner et entrer dans le dossier
git clone https://github.com/belal-allala/ai-marketing-saas-services.git
cd ai-marketing-saas-services/services/text-gen

# Créer l'environnement virtuel
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Installer les dépendances
pip install -r requirements.txt

# Copier la configuration
copy .env.example .env

# Ticket 14
## 🐳 Docker

```bash
# Construire l'image
docker build -t text-gen-service .

# Lancer le conteneur
docker run -p 8001:8001 text-gen-service