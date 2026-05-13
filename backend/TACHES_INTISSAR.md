# 📋 TÂCHES - INTISSAR (AI/Python Developer)

## 👤 Profil

**Nom**: Intissar
**Rôle**: AI/Python Developer - FastAPI Services Lead
**Expertise**: Machine Learning, NLP, FastAPI, Python, HuggingFace Transformers
**Responsable**: Services IA FastAPI (Texte, Voix, Vidéo, Prompt-Gen)

---

## 🎯 Objectifs

- Développer et maintenir les services IA FastAPI
- Optimiser les modèles pour CPU
- Assurer la qualité du code et la documentation Swagger
- Implémenter le système de cache Redis

---

## 📦 Services Responsables

### 1. Service Text-Generation ✅ (Terminé)
- **Status**: ✅ Terminé et documenté
- **Fichier**: `services/text-gen/`
- **Documentation**: CAHIER_CHARGE_INTISAR.md

### 2. Service Prompt-Gen (Design System Generator) 🎨
- **Status**: ⚠️ À finaliser
- **Fichier**: `services/prompt-gen/`
- **Priorité**: 🔴 HAUTE

### 3. Service Voice-Generation 🎙️
- **Status**: ⚠️ Documentation Swagger à compléter
- **Fichier**: `services/voice-gen/`
- **Priorité**: 🟡 MOYENNE

### 4. Service Video-Generation 🎬
- **Status**: ⚠️ À vérifier et tester
- **Fichier**: `services/video-gen/`
- **Priorité**: 🟢 NORMALE

---

## 📝 Liste des Tâches

### 🔴 Priorité HAUTE

#### 1. Finaliser le Service Prompt-Gen (Design System Generator)

**Emplacement**: `services/prompt-gen/`

**Tâches**:
- [ ] Vérifier que tous les endpoints fonctionnent correctement
- [ ] Ajouter la documentation Swagger complète selon `SWAGGER_STANDARD.md`
- [ ] Implémenter l'endpoint de génération de Design System:
  ```python
  POST /api/v1/generate/design-system
  {
    "prompt": "Create a modern tech brand design system",
    "industry": "Technology",
    "target_audience": "Young professionals",
    "brand_values": ["Innovation", "Trust"],
    "language": "en"
  }
  ```
- [ ] Retourner le format JSON attendu par le backend:
  ```json
  {
    "brand_name": "...",
    "industry": "...",
    "color_palette": {...},
    "typography": {...},
    "voice_guidelines": "...",
    "tone_guidelines": "...",
    "visual_style": {...}
  }
  ```
- [ ] Tester la génération avec différents prompts
- [ ] Créer des templates de prompts optimisés
- [ ] Ajouter le système de cache Redis
- [ ] Tester la performance (temps de génération < 30 sec)
- [ ] Créer les tests unitaires (`tests/`)

**Livrables**:
- Service prompt-gen fonctionnel avec Swagger
- Tests unitaires passants
- Documentation complète
- Performance optimale

---

#### 2. Implémenter le System de Cache Redis pour TOUS les Services

**Emplacement**: Tous les services `text-gen/`, `image-gen/`, `video-gen/`, `voice-gen/`, `prompt-gen/`

**Tâches**:
- [ ] Créer un module shared de cache Redis:
  ```python
  # services/shared/redis_cache.py
  ```
- [ ] Implémenter le caching des réponses:
  - Clé de cache basée sur le hash du prompt + paramètres
  - TTL configurable (par défaut: 24h)
  - Invalidation manuelle possible
- [ ] Ajouter les endpoints de cache:
  ```
  GET /api/v1/cache/stats
  DELETE /api/v1/cache/clear
  ```
- [ ] Documenter le fonctionnement dans Swagger
- [ ] Tester le taux de cache hit (> 20% attendu)

**Livrables**:
- Module Redis partagé
- Cache implémenté sur tous les services
- Endpoints de cache fonctionnels
- Documentation

---

### 🟡 Priorité MOYENNE

#### 3. Compléter la Documentation Swagger - Service Voice-Gen

**Emplacement**: `services/voice-gen/`

**Tâches**:
- [ ] Lire `SWAGGER_STANDARD.md`
- [ ] Mettre à jour `app/main.py` avec la documentation Swagger standard
- [ ] Documenter tous les endpoints avec:
  - `summary` et `description`
  - `request` models Pydantic avec `Field` et `description`
  - `response` models documentés
  - Exemples dans `json_schema_extra`
  - Codes HTTP dans `responses`
- [ ] Tester Swagger UI sur `http://localhost:8003/docs`

**Livrables**:
- Swagger documentation complète
- Swagger UI fonctionnel

---

#### 4. Optimiser les Modèles pour CPU

**Emplacement**: Tous les services IA

**Tâches**:
- [ ] Vérifier que tous les modèles utilisent:
  - Quantization 8-bit (`load_in_8bit=True`)
  - Attention slicing
  - Lazy loading
- [ ] Mesurer la consommation mémoire pour chaque modèle
- [ ] Optimiser les temps de génération:
  - Text-gen: < 5 sec (500 tokens)
  - Image-gen: < 60 sec
  - Video-gen: < 120 sec
  - Voice-gen: < 30 sec
- [ ] Documenter les benchmarks dans chaque README

**Livrables**:
- Modèles optimisés CPU
- Benchmarks documentés
- Consommation mémoire réduite

---

### 🟢 Priorité NORMALE

#### 5. Créer les Tests Unitaires pour Tous les Services

**Emplacement**: `services/{service-name}/tests/`

**Tâches**:
- [ ] Créer des tests pour chaque endpoint:
  ```python
  # tests/test_endpoints.py
  def test_generate_text():
      response = client.post("/api/v1/generate/text", json={...})
      assert response.status_code == 200
  ```
- [ ] Tester les cas d'erreur:
  - Prompt vide
  - Modèle inexistant
  - Paramètres invalides
- [ ] Tester le cache:
  - Premier appel → cache miss
  - Deuxième appel → cache hit
- [ ] Viser 70%+ de couverture
- [ ] Utiliser pytest et pytest-asyncio

**Livrables**:
- Tests unitaires complets
- Coverage > 70%
- Tests passants

---

#### 6. Implémenter le Logging Structuré

**Emplacement**: Tous les services

**Tâches**:
- [ ] Configurer le logging JSON:
  ```python
  logging.basicConfig(
      level=logging.INFO,
      format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
  )
  ```
- [ ] Logger les événements importants:
  - Début/fin de génération
  - Erreurs avec stack trace
  - Cache hit/miss
  - Temps de génération
- [ ] Utiliser des niveaux de log appropriés:
  - INFO: opérations normales
  - WARNING: événements inattendus mais non critiques
  - ERROR: erreurs à corriger
- [ ] Documenter le format des logs

**Livrables**:
- Logging structuré implémenté
- Logs exploitables
- Documentation

---

#### 7. Créer les Fichiers de Configuration

**Emplacement**: `services/{service-name}/config/`

**Tâches**:
- [ ] Créer `models.yaml` pour chaque service:
  ```yaml
  models:
    model-name:
      provider: huggingface
      model_id: org/model-name
      parameters:
        max_tokens: 2048
        temperature: 0.7
      requirements:
        memory: "8GB RAM"
      languages: [FR, EN, ES]
  ```
- [ ] Créer `.env.example` avec toutes les variables:
  ```bash
  # Redis
  REDIS_URL=redis://localhost:6379/0
  CACHE_ENABLED=true

  # HuggingFace
  HF_TOKEN=your_token_here
  HF_CACHE_DIR=./models

  # API
  API_PORT=8001
  DEBUG=false
  ```
- [ ] Documenter chaque variable

**Livrables**:
- Fichiers de configuration complets
- Documentation des variables

---

#### 8. Vérifier et Corriger les Bugs du Service Video-Gen

**Emplacement**: `services/video-gen/`

**Tâches**:
- [ ] Lire le README du service
- [ ] Tester tous les endpoints:
  - POST `/api/v1/generate/video`
  - GET `/api/v1/models`
  - GET `/api/v1/health`
- [ ] Identifier les bugs potentiels:
  - Génération échoue
  - Timeout
  - Mémoire insuffisante
- [ ] Corriger les bugs identifiés
- [ ] Tester avec différents paramètres
- [ ] Documenter les résultats

**Livrables**:
- Bugs identifiés et corrigés
- Tests fonctionnels
- Documentation mise à jour

---

## 🔧 Responsabilités Uniques (Ne Pas Chevaucher)

### ✅ CE QUE INTISSAR DOIT FAIRE

- Développer les services FastAPI (Python)
- Travailler avec les modèles HuggingFace
- Implémenter la logique de génération IA
- Optimiser les modèles pour CPU
- Créer la documentation Swagger
- Implémenter le cache Redis
- Créer les tests unitaires Python

### ❌ CE QUE INTISSAR NE DOIT PAS FAIRE

- **Ne pas** toucher au backend Laravel (c'est le travail de Belal)
- **Ne pas** travailler sur le frontend Vue.js
- **Ne pas** configurer la base de données PostgreSQL
- **Ne pas** implémenter l'intégration Stripe
- **Ne pas** modifier la structure du projet principal

---

## 📊 Indicateurs de Performance

### Objectifs

- ✅ Tous les services IA fonctionnels
- ✅ Documentation Swagger complète à 100%
- ✅ Cache Redis implémenté avec > 20% de hit rate
- ✅ Tests unitaires avec > 70% de couverture
- ✅ Temps de génération optimisés (CPU)
- ✅ Zéro bug critique

### Deadlines

- **Semaine 1**: Finaliser prompt-gen + Swagger voice-gen
- **Semaine 2**: Cache Redis + optimisations CPU
- **Semaine 3**: Tests unitaires + logging
- **Semaine 4**: Corrections finales + documentation

---

## 🤝 Coordination avec l'Équipe

### Dépendances

**De Intissar vers Belal**:
- Fournir les URLs des services IA pour l'intégration backend
- Documenter les formats de requête/réponse attendus
- Signaler les changements d'API

**De Intissar vers Salma**:
- Coordonner les tests d'image-gen
- Partager les modules Redis partagés

### Communication

- **Daily standup**: 15 min chaque matin pour synchroniser
- **Slack**: Channel `#dev-ai` pour les questions techniques
- **GitHub Issues**: Pour suivre les bugs et tâches

---

## 📚 Ressources

- [Standard Swagger](../services/SWAGGER_STANDARD.md)
- [Architecture Backend](../ARCHITECTURE_BACKEND_COMPLETE.md)
- [Cahier des Charges Text-Gen](../CAHIER_CHARGE_INTISAR.md)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [HuggingFace Transformers](https://huggingface.co/docs/transformers/)

---

**Version**: 1.0
**Date**: 5 Mai 2026
**Assigné**: Intissar
**Statut**: 🚀 En cours
