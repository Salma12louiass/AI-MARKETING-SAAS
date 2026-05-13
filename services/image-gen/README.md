# AI Marketing Image Generation Service 🎨

Service de génération d'images par IA optimisé pour CPU, utilisant des modèles open source (Stable Diffusion, SDXL, DeepFloyd IF).

## 🎯 Mission

Fournir un service IA **flexible, multilingue et performant** pour générer des visuels marketing, avec une architecture qui permet d'ajouter facilement de nouveaux modèles ou APIs hébergées.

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
Diffusers            → HuggingFace diffusion models
PyTorch              → Deep learning framework
Stable Diffusion     → Modèles de génération d'images
Redis                → Cache distribué
Prometheus           → Métriques & monitoring
```

### Modèles Supportés

| Modèle | Paramètres | Mémoire | Vitesse | Cas d'usage |
|--------|-----------|---------|---------|------------|
| **Stable Diffusion 1.5** | 860M | 8GB RAM | ⚡ Rapide | Produits, logos, social media |
| **Stable Diffusion 2.1** | 890M | 8GB RAM | ⚡ Rapide | Meilleure qualité, textures |
| **SDXL Base 1.0** | 3.5B | 16GB RAM | 🐌 Qualité | High-end, print, bannières |
| **DeepFloyd IF-I-1.0** | 4.3B | 12GB RAM | ⚖️ Équilibré | Réalisme, photos produits |

## 🚀 Démarrage Rapide

### Prérequis

```bash
- Python 3.11+
- Docker (optionnel)
- Redis (pour le cache)
- 8-16GB RAM (selon modèle)
- 5-10GB disque pour les modèles
```

### Installation

```bash
# Cloner le repository
git clone https://github.com/belal-allala/ai-marketing-saas-services.git
cd ai-marketing-saas-services
cd image-gen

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
uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
```

### Avec Docker

```bash
# Construire l'image
docker build -t image-gen-service .

# Lancer le service
docker run -p 8002:8002 image-gen-service
```

## 📡 API Endpoints

### 1. Générer une Image

```bash
POST /api/v1/generate/image

{
  "prompt": "Un produit marketing élégant, chaussure de sport rouge sur fond blanc, lumière professionnelle",
  "model": "stable-diffusion-1.5",
  "size": "768x768",
  "num_inference_steps": 50,
  "guidance_scale": 7.5,
  "language": "fr"
}
```

**Réponse :**
```json
{
  "success": true,
  "image_id": "img_abc123",
  "image_base64": "iVBORw0KGgoAAAANSUhEUg...",
  "image_format": "PNG",
  "width": 768,
  "height": 768,
  "model": "stable-diffusion-1.5",
  "provider": "huggingface",
  "prompt": "Un produit marketing...",
  "steps": 50,
  "guidance_scale": 7.5,
  "generation_time_ms": 5432,
  "cache_hit": false
}
```

### 2. Lister les Modèles

```bash
GET /api/v1/models
```

**Réponse :**
```json
{
  "models": {
    "stable-diffusion-1.5": {
      "model_id": "stable-diffusion-1.5",
      "name": "Stable Diffusion 1.5",
      "parameters": "860M",
      "image_sizes": ["512x512", "768x768"],
      "default_size": "768x768",
      "strengths": ["Fast", "Good Quality"],
      "use_cases": ["Product Photos", "Marketing Visuals"],
      "memory_required": "8GB RAM",
      "avg_generation_time": "3-8s",
      "languages": ["FR", "EN", "ES", "DE", "IT"]
    }
  },
  "default": "stable-diffusion-1.5",
  "total": 4
}
```

### 3. Health Check

```bash
GET /api/v1/health
```

## 🌍 Multilingue

Le service supporte automatiquement 7 langues pour les prompts :

- ✅ **Français (FR)** - "Une chaussure rouge élégante"
- ✅ **English (EN)** - "An elegant red shoe"
- ✅ **Español (ES)** - "Un zapato rojo elegante"
- ✅ **Deutsch (DE)** - "Ein eleganter roter Schuh"
- ✅ **Italiano (IT)** - "Una scarpa elegante rossa"
- ✅ **Português (PT)** - "Um sapato elegante vermelho"
- ✅ **Nederlands (NL)** - "Een elegante rode schoen"

### Détection Automatique

```python
# Input français → Détection automatique
{
  "prompt": "Une chaussure rouge sur fond blanc",
  "language": "auto"  # Détectera "fr" automatiquement
}

# Spécifier la langue
{
  "prompt": "Red shoe on white background",
  "language": "en"  # Force la génération en anglais
}
```

## ⚡ Optimisations CPU

Le service est optimisé pour fonctionner **sans GPU** :

### 1. Attention Slicing
```python
# Réduit la consommation mémoire
pipeline.enable_attention_slicing()
```

### 2. Lazy Loading
```python
# Les modèles sont chargés à la demande
# Pas de chargement au démarrage
```

### 3. Model Caching
```python
# Max 1 modèle en mémoire (CPU)
# Les modèles inutilisés sont déchargés
```

### 4. FP16 Variants
```python
# Utilise des variants fp16 pour réduire mémoire
variant="fp16"
```

## 🔧 Configuration

### Fichier de Configuration

`config/models.yaml` - Centralise tous les modèles :

```yaml
models:
  stable-diffusion-1.5:
    provider: huggingface
    model_id: runwayml/stable-diffusion-v1-5
    parameters:
      default_size: [768, 768]
      default_steps: 50
      default_guidance_scale: 7.5
    requirements:
      memory: "8GB RAM"
    languages: [FR, EN, ES, DE, IT, PT, NL]
    use_cases: [Product Photos, Marketing Visuals]
```

### Variables d'Environnement

`.env` - Configuration locale :

```bash
# Debug mode
DEBUG=false

# Cache Redis
REDIS_URL=redis://localhost:6379/1
CACHE_TTL=3600

# HuggingFace (optionnel)
HF_TOKEN=your_token_here
HF_CACHE_DIR=./models

# Service Configuration
MAX_LOADED_MODELS=1
MAX_CONCURRENT_REQUESTS=3
GENERATION_TIMEOUT=120

# Image Storage
IMAGE_OUTPUT_DIR=./generated_images
IMAGE_QUALITY=95
MAX_IMAGE_SIZE_MB=10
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

| Modèle | Temps (50 steps) | Mémoire | Qualité |
|--------|-----------------|---------|---------|
| SD 1.5 | 3-8 sec | 8GB | ⭐⭐⭐⭐ |
| SD 2.1 | 4-10 sec | 8GB | ⭐⭐⭐⭐ |
| SDXL | 8-15 sec | 16GB | ⭐⭐⭐⭐⭐ |
| IF-I | 10-20 sec | 12GB | ⭐⭐⭐⭐⭐ |

*Mesures sur CPU Intel i7, 16GB RAM*

## 🚀 Extensibilité - Ajouter un Nouveau Modèle

### Étape 1 : Ajouter dans `config/models.yaml`

```yaml
models:
  mon-nouveau-modele:
    provider: huggingface
    model_id: organisation/Nouveau-Modele
    parameters:
      default_size: [768, 768]
      default_steps: 50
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

## 🔮 Ajouter une API Hébergée (Futur)

L'architecture est prête pour ajouter des APIs hébergées :

```python
# app/providers/openai_provider.py

class OpenAIProvider(BaseImageProvider):
    """Provider pour OpenAI DALL-E"""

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
curl http://localhost:8002/metrics
```

## 📈 Monitoring

### Métriques Disponibles

- `image_generations_total` - Nombre total de générations
- `image_generation_latency_ms` - Temps de génération
- `image_steps_total` - Nombre total de steps
- Taux de succès/erreur par modèle

### Alerts Recommandés

- ⚠️ Latence > 30 secondes
- ⚠️ Taux d'erreur > 5%
- ⚠️ Mémoire > 90%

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

- [Cahier des Charges Intisar](../CAHIER_CHARGE_INTISAR_IMAGE.md)
- [Architecture Technique](../GUIDE_TECHNIQUE_MVP.md)
- [API Documentation](http://localhost:8002/docs)

## 🆘 Support

Pour toute question :

- **Issues GitHub** : [Créer une issue](https://github.com/belal-allala/ai-marketing-saas-services/issues)
- **Slack** : #dev-ai
- **Email** : dev@example.com

---

**Version** : 1.0.0
**Développeur** : salma (AI/Python Developer)
**Scrum Master** : [Votre Nom]
**Status** : 🚀 En développement actif

**Dernière mise à jour** : 27 Avril 2026
