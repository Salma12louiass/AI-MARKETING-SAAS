# 🎬 Video Generation Service

**Service de génération de vidéos marketing par IA** - Partie de l'architecture AI Marketing SaaS

## 📋 Description

Service FastAPI pour la génération de vidéos marketing utilisant des modèles open source optimisés pour CPU.

## 🚀 Fonctionnalités

- ✅ **Génération texte-vers-vidéo** à partir de descriptions textuelles
- ✅ **Modèles open source** : Zeroscope, ModelScope, AnimateDiff
- ✅ **Multi-format** : TikTok (9:16), YouTube (16:9), Carré (1:1)
- ✅ **Multilingue** : Support FR, EN, ES, DE, IT
- ✅ **CPU-optimized** : Fonctionne sans GPU
- ✅ **Cache intelligent** : Redis pour éviter régénérations
- ✅ **API RESTful** : Documentation FastAPI intégrée

## 🏗️ Architecture

```
video-gen/
├── app/
│   ├── main.py                    # FastAPI app entry
│   ├── core/                      # Config, logging
│   ├── models/                    # Pydantic models
│   ├── providers/                 # Video providers
│   │   ├── base.py                # BaseVideoProvider interface
│   │   └── huggingface_provider.py # Implémentation HuggingFace
│   ├── services/                  # Business logic
│   ├── api/v1/                    # API endpoints
│   └── utils/                     # Utilities
├── config/
│   └── models.yaml                # Configuration modèles
├── tests/
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## 📦 Installation

### Prérequis

- Python 3.11+
- Redis (optionnel, pour le cache)
- 16GB+ RAM recommandé pour vidéo

### Installation

```bash
# 1. Créer environnement virtuel
python -m venv venv

# 2. Activer (Windows)
venv\Scripts\activate

# 3. Installer dépendances
pip install -r requirements.txt

# 4. Copier configuration
copy .env.example .env

# 5. Lancer le service
uvicorn app.main:app --reload --host 0.0.0.0 --port 8003
```

### Docker

```bash
# Lancer avec Docker Compose
docker-compose up -d

# Voir les logs
docker-compose logs -f video-gen
```

## 📡 API Endpoints

### POST `/api/v1/generate/video`
Génère une vidéo marketing

```bash
curl -X POST "http://localhost:8003/api/v1/generate/video" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A luxury watch rotating on marble surface with dramatic lighting",
    "model": "zeroscope-small",
    "style": "cinematic",
    "aspect_ratio": "9:16",
    "duration": 4,
    "fps": 8,
    "language": "en"
  }'
```

### GET `/api/v1/models`
Liste les modèles disponibles

```bash
curl http://localhost:8003/api/v1/models
```

### GET `/api/v1/health`
Health check

```bash
curl http://localhost:8003/api/v1/health
```

## 🎨 Modèles Disponibles

| Modèle | Durée Max | Résolution | Temps Gén. | Usage |
|--------|-----------|------------|------------|-------|
| **zeroscope-small** | 4s | 576x1024 | 30-60s | TikTok, Reels, Shorts |
| **zeroscope-medium** | 8s | 1024x1024 | 60-120s | YouTube, Demos |
| **modelscope** | 4s | 768x768 | 45-90s | Ads, Cinematic |
| **animatediff** | 6s | 512x512 | 40-80s | Animation, Cartoons |

## 🎯 Cas d'Usage

- **Social Media** : Contenu TikTok, Reels, Shorts
- **Publicités** : Video ads Facebook/Instagram
- **Demos Produits** : Showcase animations
- **Teasers** : Campagne previews
- **Explainers** : Videos animées

## 🔧 Configuration

Modifier `config/models.yaml` pour ajuster :

- Modèles disponibles
- Paramètres de génération
- Stratégies de fallback
- Configuration du cache
- Limites de performance

## 📊 Performance

### Temps de Génération (CPU-only)

- **Zeroscope Small** : 30-60 secondes
- **Zeroscope Medium** : 60-120 secondes
- **ModelScope** : 45-90 secondes
- **AnimateDiff** : 40-80 secondes

### Optimisations CPU

- Attention slicing pour réduire mémoire
- Lazy loading des modèles
- Max 1 modèle en mémoire
- Limité à 2 générations concurrentes

## 🧪 Tests

```bash
# Lancer les tests
pytest tests/

# Avec coverage
pytest --cov=app tests/
```

## 📝 Documentation

- **API Docs** : http://localhost:8003/docs (Swagger)
- **ReDoc** : http://localhost:8003/redoc

## 🤝 Contribution

1. Créer une branche `feature/xxx`
2. Committer avec messages clairs
3. Pusher et créer une PR
4. Attendre review

## 📄 Licence

Propriétaire - AI Marketing SaaS

---

**Version** : 1.0.0
**Développeur** : Video Generation Team
**Date** : Avril 2026
