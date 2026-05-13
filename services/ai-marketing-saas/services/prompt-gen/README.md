# Prompt Engineering Service

Service d'optimisation et de génération de prompts marketing par IA pour AI Marketing SaaS.

## 🎯 Objectif

Ce service fournit des capacités d'optimisation de prompts marketing utilisant des LLMs open source, avec un système de templates marketing prédéfinis et des fonctionnalités de A/B testing pour comparer l'efficacité des prompts.

## ✨ Fonctionnalités

- **Optimisation de Prompts** : Amélioration automatique de prompts marketing
- **Système de Templates** : Templates marketing prédéfinis (Instagram, Email, E-commerce, Vidéo, Ads)
- **A/B Testing** : Comparaison statistique de variantes de prompts
- **Architecture Flexible** : Support de modèles open source et APIs hébergées
- **Cache Redis** : Optimisation des performances
- **Monitoring** : Métriques Prometheus et health checks

## 🏗️ Architecture

```
prompt-gen/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── endpoints.py          # API endpoints
│   ├── core/
│   │   ├── config.py                 # Configuration
│   │   ├── logging.py                # Logging setup
│   │   └── dependencies.py           # Dependency injection
│   ├── models/
│   │   ├── requests.py               # Request models
│   │   ├── responses.py              # Response models
│   │   └── enums.py                  # Enumerations
│   ├── providers/
│   │   ├── base.py                   # Provider interface
│   │   └── huggingface_provider.py   # HuggingFace implementation
│   └── services/
│       ├── prompt_engineering_service.py  # Main service
│       ├── template_manager.py            # Template management
│       └── ab_testing_manager.py          # A/B testing
├── templates/
│   └── marketing_templates.yaml      # Marketing templates
├── tests/
│   ├── test_providers.py
│   ├── test_services.py
│   └── test_api.py
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## 🚀 Démarrage Rapide

### Prérequis

- Python 3.11+
- Docker & Docker Compose
- Redis (optionnel, inclus dans docker-compose)

### Installation Locale

```bash
# Cloner le repository
git clone <repository-url>
cd ai-marketing-saas/services/prompt-gen

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Copier la configuration
cp .env.example .env

# Éditer .env avec votre configuration
# vim .env
```

### Lancement avec Docker

```bash
# Construire et démarrer les services
docker-compose up -d

# Vérifier les logs
docker-compose logs -f prompt-gen

# Arrêter les services
docker-compose down
```

### Lancement Manuel

```bash
# Démarrer Redis (si pas utilisé avec Docker)
redis-server --port 6379

# Démarrer le service
uvicorn app.main:app --host 0.0.0.0 --port 8004 --reload
```

## 📚 API Endpoints

### 1. Optimiser un Prompt

**POST** `/api/v1/optimize`

Optimise un prompt marketing existant.

```bash
curl -X POST "http://localhost:8004/api/v1/optimize" \
  -H "Content-Type: application/json" \
  -d '{
    "original_prompt": "Create a marketing post for my product",
    "content_type": "social_media",
    "target_audience": "young professionals",
    "goal": "increase_engagement",
    "language": "en",
    "optimization_level": "standard",
    "brand_guidelines": "professional but friendly",
    "context": "launching new productivity app"
  }'
```

**Réponse** :
```json
{
  "original_prompt": "Create a marketing post for my product",
  "optimized_prompt": "Create an engaging Instagram post targeting young professionals (25-35) for our new productivity app. The post should highlight how the app saves 2+ hours daily, include a relatable pain point about time management, feature a clear CTA to download the free trial, and use a professional yet conversational tone with relevant hashtags.",
  "improvements": [
    "Added specific target audience demographics",
    "Included concrete benefit quantification",
    "Specified platform requirements",
    "Added call-to-action details"
  ],
  "score": 8.5,
  "reasoning": "The optimized prompt provides specific constraints, target audience details, and measurable outcomes for AI generation",
  "confidence": 0.87,
  "optimization_time_ms": 1250,
  "suggestions": [
    "Consider A/B testing this prompt with different audience segments"
  ]
}
```

### 2. Générer depuis un Template

**POST** `/api/v1/generate/from-template`

Génère un prompt depuis un template marketing prédéfini.

```bash
curl -X POST "http://localhost:8004/api/v1/generate/from-template" \
  -H "Content-Type: application/json" \
  -d '{
    "template_id": "social_media_instagram_carousel",
    "parameters": {
      "product": "Fitness App Pro",
      "target_audience": "fitness enthusiasts aged 25-35",
      "brand_name": "FitLife",
      "tone": "excited",
      "action_desired": "download the app and start 7-day free trial"
    },
    "language": "en",
    "optimization_level": "standard"
  }'
```

**Templates Disponibles** :
- `social_media_instagram_carousel` - Carrousels Instagram engageants
- `email_welcome_sequence` - Séquences d'emails de bienvenue
- `product_description_ecommerce` - Descriptions produits E-commerce
- `video_script_product_demo` - Scripts de vidéos produit
- `advertisement_facebook_ads` - Publicités Facebook

### 3. Créer un Test A/B

**POST** `/api/v1/ab-test/create`

Crée un test A/B pour comparer deux prompts.

```bash
curl -X POST "http://localhost:8004/api/v1/ab-test/create" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt_a": "Create a marketing post for our product",
    "prompt_b": "Create an engaging Instagram carousel showcasing our product benefits for young professionals",
    "content_type": "social_media",
    "test_name": "Instagram post optimization test",
    "min_sample_size": 100,
    "success_metric": "engagement_rate"
  }'
```

### 4. Lister les Templates

**GET** `/api/v1/templates`

Liste tous les templates marketing disponibles.

```bash
curl "http://localhost:8004/api/v1/templates?category=social_media"
```

### 5. Health Check

**GET** `/api/v1/health`

Vérifie l'état du service.

```bash
curl "http://localhost:8004/api/v1/health"
```

## 🔧 Configuration

### Variables d'Environnement

```bash
# Application
ENVIRONMENT=development
DEBUG=true

# Serveur
HOST=0.0.0.0
PORT=8004

# CORS
CORS_ORIGINS=["http://localhost:3000","http://localhost:8080"]

# Redis
REDIS_URL=redis://localhost:6379/3
CACHE_TTL=3600

# Templates
TEMPLATES_DIR=./templates
TEMPLATES_VERSIONING=true

# LLM pour optimisation
DEFAULT_OPTIMIZER_MODEL=phi-3-3.8b
OPTIMIZATION_TEMPERATURE=0.7
MAX_OPTIMIZATION_ITERATIONS=3

# A/B Testing
AB_TESTING_ENABLED=true
MIN_SAMPLE_SIZE=100

# Monitoring
ENABLE_METRICS=true
PROMETHEUS_PORT=8005
```

## 🎨 Templates Marketing

Les templates sont définis en format YAML dans `templates/marketing_templates.yaml`.

### Structure d'un Template

```yaml
template_id: "example_template"
name: "Example Template"
category: "social_media"
description: "Description du template"
prompt_template: |
  Create a {content_type} for {product} targeting {audience}.
  Include the following elements: {elements}
  Tone: {tone}
parameters:
  - name: product
    type: string
    required: true
    description: "Product name"
  - name: audience
    type: string
    required: true
    description: "Target audience"
best_practices:
  - "Use clear, specific language"
  - "Include relevant examples"
use_cases:
  - "Product launches"
  - "Brand awareness"
```

## 🧪 Tests

```bash
# Lancer tous les tests
pytest

# Tests avec couverture
pytest --cov=app --cov-report=html

# Tests spécifiques
pytest tests/test_providers.py
pytest tests/test_services.py -v
```

## 📊 Monitoring

### Métriques Prometheus

Les métriques sont exposées sur le port 8005 :

```bash
curl http://localhost:8005/metrics
```

### Logs

Les logs sont stockés dans `logs/` avec rotation automatique.

## 🔌 Ajouter un Nouveau Provider

Le service utilise le pattern Strategy pour permettre l'ajout facile de nouveaux providers.

### Exemple : Ajouter OpenAI Provider

1. **Créer la classe du provider** :

```python
# app/providers/openai_provider.py
from .base import BasePromptProvider
from app.models.responses import PromptOptimizationResult

class OpenAIPromptProvider(BasePromptProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = OpenAI(api_key=api_key)

    async def optimize(self, prompt: str, **kwargs) -> PromptOptimizationResult:
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}]
        )
        return PromptOptimizationResult(
            original_prompt=prompt,
            optimized_prompt=response.choices[0].message.content,
            score=9.0,
            confidence=0.95
        )
```

2. **Enregistrer le provider** :

```python
# app/main.py
from app.providers.openai_provider import OpenAIPromptProvider

# Utilisation
provider = OpenAIPromptProvider(api_key=settings.OPENAI_API_KEY)
service = PromptEngineeringService(provider=provider)
```

## 🛠️ Développement

### Code Style

```bash
# Formatage avec Black
black app/ tests/

# Vérification Flake8
flake8 app/ tests/
```

### Structure de Code

- **Providers** : Implémentent `BasePromptProvider` interface
- **Services** : Logique métier et orchestration
- **Models** : Schémas Pydantic pour validation
- **API** : Endpoints FastAPI avec documentation OpenAPI

## 📈 Performance

- **Temps de réponse moyen** : 1-2 secondes pour optimisation
- **Cache hit rate** : ~85% avec Redis
- **Throughput** : 100+ requêtes/minute

## 🤝 Contribution

1. Fork le repository
2. Créer une branche feature
3. Commit les changements
4. Push vers la branche
5. Créer une Pull Request

## 📝 Licence

Ce projet fait partie d'AI Marketing SaaS.

## 🔗 Services Connexes

- [Text Generation Service](../text-gen/README.md)
- [Image Generation Service](../image-gen/README.md)
- [Video Generation Service](../video-gen/README.md)
