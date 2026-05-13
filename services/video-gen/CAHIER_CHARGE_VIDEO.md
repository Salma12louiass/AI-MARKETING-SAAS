# 📋 CAHIER DES CHARGES - SERVICE IA GÉNÉRATION DE VIDÉO
## Développeur : [Votre Nom]

---

## 🎯 MISSION

Vous êtes responsable du développement et de la maintenance du **Service IA de Génération de Vidéo** dans l'architecture AI Marketing SaaS.

**Rôle principal :** Video AI/Python Developer
**Report à :** Lead Developer + Product Owner (Scrum Master)
**Durée initiale :** Sprint 1-3 (6 semaines)

---

## 📋 CONTEXTE DU PROJET

### Plateforme
- **Nom** : AI Marketing SaaS
- **Objectif** : Plateforme SaaS de génération de contenu marketing par IA
- **Architecture** : Multi-repos (Backend Laravel, Frontend Vue.js, Services FastAPI)

### Votre Service
- **Nom** : Video Generation Service
- **Technologie** : FastAPI (Python 3.11+)
- **Responsabilité** : Génération de vidéos marketing avec modèles open source

---

## 🏗️ ARCHITECTURE TECHNIQUE À IMPLÉMENTER

### Stack Technologique

```python
Stack complet :
├── Python 3.11+
├── FastAPI 0.104+
├── Pydantic 2.0+ (Validation)
├── Diffusers 0.24+ (HuggingFace)
├── Torch 2.1+ (CPU only)
├── OpenCV (Video processing)
├── MoviePy (Video editing)
├── Redis (Cache)
├── Prometheus (Metrics)
└── Poetry (Dependency Management)
```

### Contraintes Infrastructure

**IMPORTANT : Architecture CPU-ONLY**

```python
Contraintes :
├── Pas de GPU disponible
├── Serveur dédié avec CPU multi-core
├── Optimiser pour performance CPU
└── Utiliser attention slicing pour réduire mémoire

Recommandations :
├── Zeroscope Small (rapide, 2-4s)
├── Attention slicing obligatoire
├── Max 2 générations concurrentes
└── Cache agressif (24h TTL)
```

### Architecture Flexibilité

```python
Architecture à implémenter :

Design Patterns à utiliser :
├── Strategy Pattern (pour providers)
│   └── Permute facilement entre modèles
├── Factory Pattern (pour loader)
│   └── Crée des modèles selon config
├── Repository Pattern (pour cache)
│   └── Abstraction du stockage
└── Observer Pattern (pour metrics)
    └── Track les métriques en temps réel

Extensibilité :
├── Facile d'ajouter un nouveau modèle open source
├── Facile d'ajouter une API hébergée (plus tard)
├── Configuration centralisée (YAML)
└── Plugins système (si nécessaire)
```

---

## 📦 FONCTIONNALITÉS À IMPLÉMENTER

### Sprint 1 (Semaine 1-2) : Fondations

#### 1.1 Architecture de Base ✅ DÉJÀ CRÉÉE

**Structure du projet :** ✅ Terminé

#### 1.2 Provider Base + HuggingFace ✅ DÉJÀ CRÉÉ

**Interface commune (`BaseVideoProvider`) :** ✅ Terminé

**HuggingFace Video Provider (CPU-optimized) :** ✅ Créé mais TODO

**À compléter par vous :**
- [ ] Intégrer Diffusers pour vraie génération vidéo
- [ ] Implémenter Zeroscope Small/Medium
- [ ] Ajouter ModelScope support
- [ ] Optimiser attention slicing pour CPU
- [ ] Tests unitaires pour le provider

#### 1.3 API Endpoints de Base ✅ DÉJÀ CRÉÉS

**Endpoints créés :**
- [x] POST `/api/v1/generate/video`
- [x] GET `/api/v1/models`
- [x] GET `/api/v1/health`

**À compléter :**
- [ ] Implémenter logique de génération réelle
- [ ] Ajouter endpoint pour édition vidéo
- [ ] Ajouter endpoint pour check status
- [ ] Tests API avec Postman/curl

---

### Sprint 2 (Semaine 3-4) : Features Avancées

#### 2.1 Service de Génération avec Cache

```python
# app/services/video_generation_service.py

class VideoGenerationService:
    """
    Service principal de génération de vidéo
    Responsabilités :
    - Sélection du modèle selon cas d'usage
    - Gestion du cache intelligent
    - Multilingue automatique
    - Métriques et monitoring
    """

    async def generate(
        self,
        prompt: str,
        model: str = "auto",
        duration: int = 4,
        fps: int = 8,
        aspect_ratio: str = "9:16",
        style: str = "realistic",
        language: str = "auto"
    ) -> VideoGenerationResult:
        """
        Génère une vidéo avec logique intelligente

        Features :
        - Sélection automatique du modèle si model="auto"
        - Détection automatique de la langue
        - Cache basé sur la similarité
        - Fallback automatique en cas d'erreur
        """
```

**À livrer :**
- [ ] `VideoGenerationService` complet
- [ ] Cache Redis implémenté
- [ ] Détection de langue (français, anglais, espagnol, etc.)
- [ ] Sélection automatique du modèle
- [ ] Fallback automatique

#### 2.2 Multilingue

```python
# app/utils/language_detection.py

class LanguageDetector:
    """
    Détection de langue pour le service multilingue
    Supporte : FR, EN, ES, DE, IT, PT, NL
    """

    def detect(self, text: str) -> str:
        """Détecte la langue du texte"""
        # Implémenter avec langdetect
```

**À livrer :**
- [ ] Détection de langue fonctionnelle
- [ ] Support de 7 langues minimum
- [ ] Tests avec des textes dans différentes langues

#### 2.3 Cache Intelligent pour Vidéos

```python
# app/services/cache_service.py

class CacheService:
    """
    Service de cache pour les vidéos générées
    Stratégie :
    - Clé basée sur hash du prompt + modèle
    - TTL configurable (24 heures par défaut)
    - Stockage Redis pour partage entre instances
    """
```

**À livrer :**
- [ ] Cache Redis fonctionnel
- [ ] Génération de clés robuste
- [ ] Gestion des erreurs de cache
- [ ] Compression des vidéos si nécessaire

---

### Sprint 3 (Semaine 5-6) : Production Ready

#### 3.1 Tests Complets

```python
# tests/test_service.py

class TestVideoGenerationService:

    @pytest.mark.asyncio
    async def test_generate_social_media_video(self, service):
        """Test génération vidéo social media"""
        prompt = "Product showcase of luxury watch"
        result = await service.generate(
            prompt=prompt,
            model="zeroscope-small",
            aspect_ratio="9:16"
        )
        assert result.video_path is not None
        assert result.duration_sec == 4.0
```

**À livrer :**
- [ ] Tests unitaires (providers, services)
- [ ] Tests d'intégration (API)
- [ ] Tests de performance
- [ ] Tests multilingue
- [ ] Couverture > 70%

#### 3.2 Docker & Déploiement ✅ DÉJÀ CRÉÉ

**À compléter :**
- [ ] Tester Dockerfile localement
- [ ] Tester docker-compose complet
- [ ] Déploiement sur serveur de développement
- [ ] Documentation de déploiement

#### 3.3 Optimisations CPU

**À livrer :**
- [ ] Attention slicing activé
- [ ] Optimisations mémoire (FP16 si possible)
- [ ] Benchmarking performances
- [ ] Documentation optimisations

---

## 🔄 WORKFLOW GIT - POUR VOUS

### Organisation du Repository

```
ai-marketing-saas-services (GitHub)
├── main (protégée)
├── develop (branche de développement)
└── feature/* (vos branches)
    ├── feature/video-initial-setup
    ├── feature/video-zeroscope-integration
    ├── feature/video-cache-redis
    └── feature/video-multilingue
```

### Processus Quotidien

**MATIN (Chaque jour à 9h) :**

```bash
cd "C:\Users\youcode\Desktop\conten gene\ai-marketing-saas\services"
git fetch origin
git checkout develop
git pull origin develop
```

**PENDANT LA JOURNÉE :**

```bash
# Créer/Mettre à jour votre branche
git checkout -b feature/video-ma-feature

# Coder et committer régulièrement
git add .
git commit -m "feat: add video generation with Zeroscope"

# Pousser régulièrement (2-3 fois par jour)
git push origin feature/video-ma-feature
```

### Règles Git

**Nommage des branches :**
```
feature/video-zeroscope-integration   ✅ Bon
feature/video-cache                    ✅ Bon
video123                              ❌ Mauvais
```

**Nommage des commits :**
```
feat: add zeroscope video generation   ✅ Bon
fix: resolve video memory issue        ✅ Bon
docs: update video README              ✅ Bon
changed stuff                         ❌ Mauvais
```

---

## 🎯 LIVRABLES FINAUX (Fin de Sprint 3)

À la fin des 6 semaines, vous devez avoir livré :

### Code
- [ ] Service FastAPI complet avec 3+ endpoints
- [ ] 2 providers implémentés (Zeroscope + ModelScope)
- [ ] Cache Redis fonctionnel
- [ ] Support multilingue (7+ langues)
- [ ] Tests avec couverture > 70%
- [ ] Documentation complète

### Infrastructure
- [ ] Dockerfile optimisé CPU
- [ ] Déploiement sur serveur de développement
- [ ] Monitoring basique (logs, métriques)

### Documentation
- [ ] README du service
- [ ] Documentation API (FastAPI auto-docs)
- [ ] Guide pour ajouter un nouveau modèle
- [ ] Guide de déploiement

---

## 💡 CONSEILS POUR VOUS

### Performance CPU-Only

1. **Utiliser Zeroscope Small** comme modèle principal
   - Plus rapide (30-60s vs 60-120s)
   - Plus léger (16GB RAM vs 24GB)
   - Suffisant pour social media

2. **Activer Attention Slicing**
   - Réduit la mémoire de 2x
   - Impact minimal sur qualité

3. **Limiter la concurrence**
   - Max 2 requêtes simultanées (vs 5 pour text)
   - Utiliser des queues si plus

4. **Cache agressif**
   - TTL de 24h (vidéos = gros fichiers)
   - Exact match pour prompts

### Vidéo-Specific

1. **Formats sociaux prioritaires**
   - 9:16 pour TikTok/Reels/Shorts
   - 1:1 pour Instagram Feed
   - 16:9 pour YouTube

2. **Durées courtes**
   - 2-4s optimal pour social media
   - Plus long = plus de temps gén.

3. **FPS modéré**
   - 8 FPS = tout vue + léger
   - 16 FPS = plus fluide
   - 24 FPS = très lourd

---

## 📞 SUPPORT

**Questions techniques :**
- Slack : #dev-ai
- Lead Developer : [Nom]

**Blockers critiques :**
- Appeler directement : Lead Developer

---

## 🎉 MOTIVATION

Votre travail est CRUCIAL pour le projet ! 🚀

Les vidéos sont le format le plus engageant du marketing moderne. Vous construisez quelque chose de puissant et innovant.

**Vos forces :**
- Expertise Python/FastAPI
- Connaissance des modèles vidéo IA
- Capacité à optimiser pour CPU

**Défis à relever :**
- Performance sur CPU uniquement
- Génération de qualité optimale
- Temps de génération acceptables

**Nous croyons en vous !** 💪

---

**Document créé pour :** Video AI Developer
**Date :** 28 Avril 2026
**Version** : 1.0.0

Bon courage ! 🚀
