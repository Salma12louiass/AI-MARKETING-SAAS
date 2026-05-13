# 📋 TÂCHES - SALMA (AI/Image Specialist)

## 👤 Profil

**Nom**: Salma
**Rôle**: AI/Image Generation Specialist
**Expertise**: Computer Vision, Stable Diffusion, Image Processing, Python, FastAPI
**Responsable**: Service Image-Generation + Tests & QA des Services IA

---

## 🎯 Objectifs

- Maintenir et améliorer le service image-gen
- Tester tous les services IA pour assurer la qualité
- Créer des datasets de test
- Optimiser la génération d'images
- Documenter les bugs et problèmes

---

## 📦 Services Responsables

### 1. Service Image-Generation 🎨
- **Status**: ✅ Fonctionnel (à vérifier)
- **Fichier**: `services/image-gen/`
- **Priorité**: 🔴 HAUTE
- **Documentation**: CAHIER_CHARGE_SALMA.md

### 2. Tests & Qualité des Services IA 🧪
- **Status**: ⚠️ À créer
- **Fichier**: `services/tests/`
- **Priorité**: 🟡 MOYENNE

---

## 📝 Liste des Tâches

### 🔴 Priorité HAUTE

#### 1. Vérifier et Tester le Service Image-Gen

**Emplacement**: `services/image-gen/`

**Tâches**:
- [ ] Lire le fichier README du service
- [ ] Vérifier que le service démarre correctement:
  ```bash
  cd services/image-gen
  uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
  ```
- [ ] Tester tous les endpoints:
  - `POST /api/v1/generate/image` - Génération d'image
  - `POST /api/v1/generate/image variations` - Variations d'image
  - `GET /api/v1/models` - Liste des modèles
  - `GET /api/v1/health` - Health check
  - `GET /api/v1/cache/stats` - Statistiques cache
- [ ] Tester avec différents paramètres:
  ```json
  {
    "prompt": "A luxury watch on marble surface",
    "negative_prompt": "blurry, low quality",
    "model": "stable-diffusion-xl",
    "width": 1024,
    "height": 1024,
    "num_images": 2,
    "style": "cinematic"
  }
  ```
- [ ] Vérifier la qualité des images générées
- [ ] Tester les cas d'erreur:
  - Prompt vide
  - Modèle inexistant
  - Dimensions invalides
  - Négatif: -1, 0, 10000, etc.
- [ ] Mesurer les temps de génération:
  - 512x512: < 30 sec
  - 1024x1024: < 60 sec
  - 1024x768: < 45 sec
- [ ] Documenter les bugs trouvés

**Livrables**:
- Rapport de test complet
- Liste des bugs identifiés
- Mesures de performance
- Screenshots des résultats

---

#### 2. Créer la Suite de Tests d'Intégration pour TOUS les Services IA

**Emplacement**: `services/tests/integration/`

**Tâches**:
- [ ] Créer un framework de tests d'intégration:
  ```python
  # tests/integration/conftest.py
  import pytest
  from fastapi.testclient import TestClient

  @pytest.fixture
  def text_gen_client():
      from services.text_gen.app.main import app
      return TestClient(app)

  @pytest.fixture
  def image_gen_client():
      from services.image_gen.app.main import app
      return TestClient(app)

  # ... autres services
  ```

- [ ] Créer des tests pour chaque service:

  **Test Service Text-Gen**:
  ```python
  # tests/integration/test_text_gen.py
  def test_text_generation_french():
      response = client.post("/api/v1/generate/text", json={
          "prompt": "Génère un email marketing",
          "language": "fr"
      })
      assert response.status_code == 200
      assert "text" in response.json()

  def test_text_generation_english():
      # ...

  def test_text_generation_multilingual():
      # Tester FR, EN, ES, DE, IT
  ```

  **Test Service Image-Gen**:
  ```python
  # tests/integration/test_image_gen.py
  def test_image_generation_basic():
      response = client.post("/api/v1/generate/image", json={
          "prompt": "A red apple on a table",
          "width": 512,
          "height": 512
      })
      assert response.status_code == 200
      assert "image_url" in response.json()

  def test_image_generation_with_style():
      # ...

  def test_image_generation_multiple():
      # ...
  ```

- [ ] Créer des tests de charge (load testing):
  ```python
  # tests/integration/test_load.py
  def test_concurrent_requests():
      # Tester 10 requêtes simultanées
  ```

- [ ] Créer des tests de cache:
  ```python
  # tests/integration/test_cache.py
  def test_cache_hit():
      # Même prompt → doit venir du cache
  ```

- [ ] Automatiser les tests avec GitHub Actions:
  ```yaml
  # .github/workflows/test-services.yml
  name: Test AI Services
  on: [push, pull_request]
  jobs:
    test:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v2
        - name: Run tests
          run: |
            cd services/tests
            pytest integration/ -v
  ```

**Livrables**:
- Suite de tests d'intégration complète
- Tests automatisés avec GitHub Actions
- Rapports de tests générés automatiquement

---

#### 3. Créer des Datasets de Test

**Emplacement**: `services/tests/datasets/`

**Tâches**:
- [ ] Créer un dataset de prompts pour tests:

  **Text Generation Dataset** (`test_prompts.csv`):
  ```csv
  prompt,language,expected_tokens,min_length,max_length
  "Génère un email marketing",fr,200,100,500
  "Generate a LinkedIn post",en,150,100,300
  "Crea un post para Instagram",es,150,100,300
  "Schreibe eine Produktbeschreibung",de,200,150,500
  "Scrivi una storia breve",it,300,200,600
  ```

  **Image Generation Dataset** (`test_images.csv`):
  ```csv
  prompt,style,width,height,expected_quality
  "A red apple on a wooden table",realistic,512,512,high
  "A futuristic city at sunset",cinematic,1024,768,high
  "A cartoon character",cartoon,512,512,medium
  "A luxury watch",professional,1024,1024,high
  ```

  **Video Generation Dataset** (`test_videos.csv`):
  ```csv
  prompt,duration,fps,aspect_ratio
  "A rotating product shot",4,8,9:16
  "A cinematic landscape pan",4,8,16:9
  "An animated logo reveal",3,8,1:1
  ```

  **Voice Generation Dataset** (`test_voice.csv`):
  ```csv
  text,language,speaker,duration_min,duration_max
  "Hello, welcome to our service",en,default,2,5
  "Bonjour et bienvenue",fr,female,2,5
  "Hola, bienvenidos",es,male,2,5
  ```

- [ ] Créer des scripts pour lancer les tests sur les datasets:
  ```python
  # tests/datasets/run_dataset_tests.py
  import pandas as pd
  import requests

  def test_text_generation():
      df = pd.read_csv('test_prompts.csv')
      results = []

      for _, row in df.iterrows():
          response = requests.post(
              "http://localhost:8001/api/v1/generate/text",
              json={
                  "prompt": row['prompt'],
                  "language": row['language']
              }
          )
          results.append({
              "prompt": row['prompt'],
              "status": response.status_code,
              "tokens": response.json().get('tokens_used')
          })

      return results
  ```

- [ ] Documenter les résultats attendus

**Livrables**:
- Datasets de test complets
- Scripts de test automatisés
- Résultats de référence (baseline)

---

### 🟡 Priorité MOYENNE

#### 4. Implémenter le Système de Monitoring et Logs

**Emplacement**: `services/monitoring/`

**Tâches**:
- [ ] Créer un système centralisé de logs:
  ```python
  # services/monitoring/logger.py
  import logging
  import json
  from datetime import datetime

  class JSONLogger:
      def __init__(self, service_name):
          self.service_name = service_name

      def log(self, level, message, extra=None):
          log_entry = {
              "timestamp": datetime.utcnow().isoformat(),
              "service": self.service_name,
              "level": level,
              "message": message,
              "extra": extra or {}
          }
          print(json.dumps(log_entry))
  ```

- [ ] Implémenter le tracking des métriques:
  - Temps de génération
  - Taux de succès/échec
  - Consommation mémoire
  - Cache hit rate
  - Erreurs par type

- [ ] Créer un dashboard simple avec Grafana:
  ```yaml
  # services/monitoring/grafana/dashboards/ai-services.json
  {
    "dashboard": {
      "title": "AI Services Monitoring",
      "panels": [
        {
          "title": "Generation Time (ms)",
          "targets": [...]
        },
        {
          "title": "Success Rate",
          "targets": [...]
        }
      ]
    }
  }
  ```

- [ ] Configurer des alertes:
  - Temps de génération > seuil
  - Taux d'erreur > 5%
  - Mémoire > 90%
  - Service down

**Livrables**:
- Système de logs JSON
- Dashboard Grafana
- Alertes configurées

---

#### 5. Optimiser la Qualité des Images Générées

**Emplacement**: `services/image-gen/`

**Tâches**:
- [ ] Tester tous les styles disponibles:
  - Realistic
  - Cinematic
  - Cartoon
  - Anime
  - Professional
  - Artistic

- [ ] Ajuster les paramètres pour chaque style:
  ```python
  STYLE_PRESETS = {
      "realistic": {
          "guidance_scale": 7.5,
          "num_inference_steps": 50,
          "scheduler": "DPMSolverMultistepScheduler"
      },
      "cinematic": {
          "guidance_scale": 8.0,
          "num_inference_steps": 50,
          "negative_prompt": "blurry, low quality, amateur"
      },
      # ... autres styles
  }
  ```

- [ ] Créer une galerie d'exemples pour chaque style:
  - Générer 10 images par style
  - Sauvegarder dans `services/image-gen/examples/`
  - Documenter les prompts utilisés

- [ ] Implémenter l'upscaling d'images:
  ```python
  @router.post("/upscale")
  async def upscale_image(image_url: str, scale: int = 2):
      # Implémenter l'upscaling 2x, 4x
  ```

- [ ] Tester la qualité avec des métriques:
  - FID (Fréchet Inception Distance)
  - CLIP score
  - Perceptual similarity

**Livrables**:
- Styles optimisés
- Galerie d'exemples
- Upscaling implémenté
- Métriques de qualité

---

### 🟢 Priorité NORMALE

#### 6. Créer la Documentation Utilisateur des Services IA

**Emplacement**: `services/docs/`

**Tâches**:
- [ ] Créer des guides d'utilisation:

  **Guide Text-Gen**:
  ```markdown
  # Text Generation Service - User Guide

  ## Quick Start
  ## Prompts Examples
  ## Best Practices
  ## Troubleshooting
  ```

  **Guide Image-Gen**:
  ```markdown
  # Image Generation Service - User Guide

  ## Prompt Engineering for Images
  ## Style Guide
  ## Resolution Guide
  ## Examples Gallery
  ```

- [ ] Créer des tutoriels vidéo (optionnel):
  - Comment générer du texte
  - Comment générer des images
  - Astuces de prompt engineering

- [ ] Créer un "Cheat Sheet" pour les prompts:
  ```markdown
  # Prompt Engineering Cheat Sheet

  ## Text Generation
  - ✅ Good: "Génère un email professionnel pour..."
  - ❌ Bad: "écris un mail"

  ## Image Generation
  - ✅ Good: "A luxury watch on a marble surface, cinematic lighting, 8k"
  - ❌ Bad: "a watch"
  ```

**Livrables**:
- Guides utilisateur complets
- Cheat sheets
  - Tutoriels

---

#### 7. Implémenter le Système de Feedback sur les Générations

**Emplacement**: `services/image-gen/` (à étendre aux autres services)

**Tâches**:
- [ ] Ajouter un endpoint de feedback:
  ```python
  @router.post("/feedback")
  async def submit_feedback(
      content_id: str,
      rating: int,  # 1-5
      comment: str = None
  ):
      # Sauvegarder le feedback
  ```

- [ ] Créer une base de données des feedbacks:
  ```sql
  CREATE TABLE generation_feedbacks (
      id SERIAL PRIMARY KEY,
      service VARCHAR(50),
      content_id VARCHAR(255),
      rating INT,
      comment TEXT,
      created_at TIMESTAMP DEFAULT NOW()
  );
  ```

- [ ] Analyser les feedbacks pour améliorer les modèles:
  - Identifier les prompts problématiques
  - Calculer le rating moyen par style
  - Détecter les patterns de mauvaise qualité

**Livrables**:
- Endpoint de feedback
- Base de données feedbacks
- Analytics des ratings

---

## 🔧 Responsabilités Uniques (Ne Pas Chevaucher)

### ✅ CE QUE SALMA DOIT FAIRE

- Travailler sur le service image-gen
- Tester TOUS les services IA
- Créer les datasets de test
- Implémenter les tests d'intégration
- Optimiser la qualité des images
- Créer la documentation utilisateur
- Monitorer les performances

### ❌ CE QUE SALMA NE DOIT PAS FAIRE

- **Ne pas** développer de nouveaux services (c'est le travail d'Intissar)
- **Ne pas** toucher au backend Laravel (c'est le travail de Belal)
- **Ne pas** modifier la structure des modèles IA
- **Ne pas** configurer l'infrastructure (Docker, Kubernetes)
- **Ne pas** implémenter l'authentification ou les paiements

---

## 📊 Indicateurs de Performance

### Objectifs

- ✅ Service image-gen 100% fonctionnel
- ✅ Suite de tests d'intégration avec > 80% de passage
- ✅ Datasets de test complets (100+ prompts)
- ✅ Monitoring implémenté avec dashboard
- ✅ Documentation utilisateur complète
- ✅ Zéro bug critique non documenté

### Deadlines

- **Semaine 1**: Tests image-gen + datasets
- **Semaine 2**: Tests d'intégration + monitoring
- **Semaine 3**: Optimisation qualité + documentation
- **Semaine 4**: Feedback system + finalisation

---

## 🤝 Coordination avec l'Équipe

### Dépendances

**De Salma vers Intissar**:
- Signaler les bugs trouvés dans les services
- Proposer des améliorations de performance
- Partager les résultats de tests

**De Salma vers Belal**:
- Documenter les formats d'API pour l'intégration backend
- Signaler les changements de comportement des services

### Communication

- **Daily standup**: Partager les résultats de tests
- **Slack**: Channel `#dev-qa` pour les bugs et tests
- **GitHub Issues**: Créer des issues pour chaque bug trouvé

---

## 📚 Ressources

- [Architecture Backend](../ARCHITECTURE_BACKEND_COMPLETE.md)
- [Cahier des Charges Image-Gen](../CAHIER_CHARGE_SALMA.md)
- [Standard Swagger](../services/SWAGGER_STANDARD.md)
- [Stable Diffusion Documentation](https://stability.ai/)
- [Pytest Documentation](https://docs.pytest.org/)

---

**Version**: 1.0
**Date**: 5 Mai 2026
**Assigné**: Salma
**Statut**: 🚀 En cours
