# 📋 TÂCHES - BELAL (Backend/Fullstack Lead)

## 👤 Profil

**Nom**: Belal
**Rôle**: Backend/Fullstack Developer - Technical Lead
**Expertise**: Laravel, Vue.js/Nuxt.js, PostgreSQL, Architecture SaaS, DevOps
**Responsable**: Backend Laravel + Intégration Globale + Déploiement

---

## 🎯 Objectifs

- Implémenter le backend Laravel complet selon l'architecture définie
- Créer la base de données PostgreSQL
- Intégrer tous les services IA
- Implémenter l'authentification et la gestion multi-tenant
- Intégrer Stripe pour les paiements
- Créer l'API RESTful
- Gérer le déploiement

---

## 📦 Composants Responsables

### 1. Backend Laravel 🐘
- **Status**: ⚠️ À créer
- **Fichier**: `backend/`
- **Priorité**: 🔴 CRITIQUE

### 2. Base de Données PostgreSQL 🗄️
- **Status**: ⚠️ À créer
- **Priorité**: 🔴 CRITIQUE

### 3. Intégration Services IA 🔌
- **Status**: ⚠️ À faire
- **Priorité**: 🔴 HAUTE

### 4. Authentification & Multi-Tenancy 🔐
- **Status**: ⚠️ À créer
- **Priorité**: 🔴 CRITIQUE

### 5. Système de Paiement Stripe 💳
- **Status**: ⚠️ À créer
- **Priorité**: 🔴 HAUTE

### 6. API RESTful 🌐
- **Status**: ⚠️ À créer
- **Priorité**: 🔴 CRITIQUE

---

## 📝 Liste des Tâches

### 🔴 CRITIQUE - Phase 1: Setup & Architecture

#### 1. Initialiser le Projet Laravel

**Emplacement**: `backend/`

**Tâches**:
- [ ] Créer un nouveau projet Laravel 10:
  ```bash
  composer create-project laravel/laravel backend
  cd backend
  ```

- [ ] Configurer l'environnement:
  ```bash
  cp .env.example .env
  php artisan key:generate
  ```

- [ ] Configurer la base de données dans `.env`:
  ```bash
  DB_CONNECTION=pgsql
  DB_HOST=127.0.0.1
  DB_PORT=5432
  DB_DATABASE=ai_marketing_saas
  DB_USERNAME=postgres
  DB_PASSWORD=your_password
  ```

- [ ] Installer les packages nécessaires:
  ```bash
  composer require laravel/sanctum
  composer require laravel/cashier
  composer require predis/predis
  composer require spatie/laravel-permission
  composer require intervention/image
  composer require pusher/pusher-php-server
  ```

- [ ] Publier les configurations:
  ```bash
  php artisan vendor:publish --provider="Laravel\Sanctum\SanctumServiceProvider"
  php artisan vendor:publish --provider="Spatie\Permission\PermissionServiceProvider"
  ```

- [ ] Configurer la structure modulaire:
  ```bash
  mkdir -p app/Modules/{Auth,Users,Tenants,Billing,Campaigns,Content,DesignSystems,AI}
  mkdir -p app/Core/{Traits,Exceptions,Interfaces,Middleware}
  mkdir -p app/Repositories/{Contracts,Abstracts}
  ```

**Livrables**:
- Projet Laravel initialisé
- Configuration modulaire en place
- Packages installés

---

#### 2. Créer Toutes les Migrations Database

**Emplacement**: `backend/database/migrations/`

**Tâches**:
- [ ] Créer les migrations dans l'ordre:

  **1. Users & Tenants**:
  ```bash
  php artisan make:migration create_tenants_table
  php artisan make:migration create_users_table
  php artisan make:migration create_password_reset_tokens_table
  php artisan make:migration create_personal_access_tokens_table
  ```

  **2. Billing**:
  ```bash
  php artisan make:migration create_subscriptions_table
  php artisan make:migration create_invoices_table
  php artisan make:migration create_payment_methods_table
  php artisan make:migration create_credit_transactions_table
  php artisan make:migration create_credit_packages_table
  ```

  **3. Campaigns**:
  ```bash
  php artisan make:migration create_campaigns_table
  php artisan make:migration create_campaign_contents_table
  ```

  **4. Content & Design Systems**:
  ```bash
  php artisan make:migration create_generated_content_table
  php artisan make:migration create_content_templates_table
  php artisan make:migration create_design_systems_table
  php artisan make:migration create_design_system_generations_table
  ```

  **5. Analytics & Configuration**:
  ```bash
  php artisan make:migration create_analytics_events_table
  php artisan make:migration create_usage_statistics_table
  php artisan make:migration create_system_settings_table
  php artisan make:migration create_ai_service_configs_table
  php artisan make:migration create_tenant_settings_table
  ```

- [ ] Implémenter chaque migration selon `ARCHITECTURE_BACKEND_COMPLETE.md`
- [ ] Ajouter les indexes et contraintes foreign keys
- [ ] Tester les migrations:
  ```bash
  php artisan migrate:fresh
  ```

**Livrables**:
- 20+ migrations créées
- Base de données structurée
- Migrations testées

---

#### 3. Créer les Modèles Eloquent

**Emplacement**: `backend/app/Modules/{Module}/Models/`

**Tâches**:
- [ ] Créer les modèles principaux:

  ```bash
  php artisan make:model Tenant
  php artisan make:model User
  php artisan make:model Subscription
  php artisan make:model Invoice
  php artisan make:model PaymentMethod
  php artisan make:model CreditTransaction
  php artisan make:model Campaign
  php artisan make:model CampaignContent
  php artisan make:model GeneratedContent
  php artisan make:model ContentTemplate
  php artisan make:model DesignSystem
  php artisan make:model DesignSystemGeneration
  ```

- [ ] Implémenter chaque modèle selon l'architecture:
  - Traits: HasTenant, HasCredits
  - Relations: belongsTo, hasMany, belongsToMany
  - Scopes: active, byTenant, byType
  - Casts: dates, json, decimal

- [ ] Créer les modèles de repository:
  ```php
  // app/Repositories/Contracts/TenantRepositoryInterface.php
  interface TenantRepositoryInterface extends BaseRepositoryInterface
  {
      public function findBySlug(string $slug): ?Tenant;
      public function findActive(): Collection;
  }

  // app/Repositories/Eloquent/TenantRepository.php
  class TenantRepository extends BaseRepository implements TenantRepositoryInterface
  {
      protected function getModel(): Model
      {
          return new Tenant();
      }
      // ...
  }
  ```

**Livrables**:
- 15+ modèles Eloquent créés
- Repository pattern implémenté
- Relations et scopes fonctionnels

---

#### 4. Implémenter l'Authentification & Multi-Tenancy

**Emplacement**: `backend/app/Modules/Auth/`

**Tâches**:
- [ ] Configurer Laravel Sanctum:
  ```php
  // config/sanctum.php
  'stateful' => explode(',', env('SANCTUM_STATEFUL_DOMAINS', sprintf(
      '%s%s',
      'localhost,localhost:3000,127.0.0.1,127.0.0.1:8000',
      env('APP_URL') ? ','.parse_url(env('APP_URL'), PHP_URL_HOST) : ''
  ))),
  ```

- [ ] Créer les contrôleurs d'auth:
  ```php
  // app/Modules/Auth/Controllers/AuthController.php
  // - register()
  // - login()
  // - logout()
  // - me()
  // - forgotPassword()
  // - resetPassword()
  ```

- [ ] Créer les Form Requests:
  ```php
  php artisan make:request Auth/RegisterRequest
  php artisan make:request Auth/LoginRequest
  php artisan make:request Auth/ResetPasswordRequest
  ```

- [ ] Implémenter le middleware TenantMiddleware:
  ```php
  // app/Core/Middleware/TenantMiddleware.php
  public function handle($request, Closure $next)
  {
      $tenant = $this->resolveTenant($request);
      if (!$tenant) {
          throw new TenantNotFoundException();
      }

      // Bind tenant to container
      app()->instance('currentTenant', $tenant);

      return $next($request);
  }

  protected function resolveTenant($request): ?Tenant
  {
      // By subdomain, domain, or header
      $subdomain = $request->getHost();
      return Tenant::where('subdomain', $subdomain)->first();
  }
  ```

- [ ] Créer le middleware CheckCreditsMiddleware:
  ```php
  // app/Core/Middleware/CheckCreditsMiddleware.php
  public function handle($request, Closure $next, int $creditsRequired = 1)
  {
      if (!auth()->user()->hasCredits($creditsRequired)) {
          throw new InsufficientCreditsException();
      }
      return $next($request);
  }
  ```

- [ ] Créer les routes API:
  ```php
  // routes/api.php
  Route::prefix('v1')->group(function () {
      Route::prefix('auth')->group(function () {
          Route::post('/register', [AuthController::class, 'register']);
          Route::post('/login', [AuthController::class, 'login']);
          Route::post('/logout', [AuthController::class, 'logout'])->middleware('auth:sanctum');
          Route::get('/me', [AuthController::class, 'me'])->middleware('auth:sanctum');
      });
  });
  ```

**Livrables**:
- Authentification fonctionnelle
- Multi-tenancy isolé
- Middleware de crédits
- Routes API documentées

---

#### 5. Implémenter le Système de Crédits

**Emplacement**: `backend/app/Services/`

**Tâches**:
- [ ] Créer le CreditService:
  ```php
  // app/Services/CreditService.php
  class CreditService
  {
      public function getBalance(User $user): int;
      public function hasCredits(User $user, int $amount): bool;
      public function deductCredits(User $user, int $amount, string $description, array $metadata = []): CreditTransaction;
      public function addCredits(User $user, int $amount, string $description, array $metadata = []): CreditTransaction;
      public function addCreditsToTenant(Tenant $tenant, int $amount, string $description): void;
      public function refundCredits(User $user, int $amount, string $reason): CreditTransaction;
      public function getUsageStats(User $user, int $days = 30): array;
  }
  ```

- [ ] Implémenter le calcul des crédits par type:
  ```php
  // config/credits.php
  return [
      'text' => [
          'base' => 1,
          'per_token' => 0.002,
      ],
      'image' => [
          'base' => 10,
          'per_image' => 10,
      ],
      'video' => [
          'base' => 50,
          'per_second' => 10,
      ],
      'voice' => [
          'base' => 5,
          'per_second' => 1,
      ],
      'design_system' => 50,
  ];
  ```

- [ ] Créer les observers pour traquer les crédits:
  ```php
  // app/Observers/UserObserver.php
  class UserObserver
  {
      public function created(User $user)
      {
          // Give initial credits on registration
          app(CreditService::class)->addCredits(
              $user,
              config('credits.initial_amount', 100),
              'Welcome bonus'
          );
      }
  }
  ```

**Livrables**:
- Service de crédits fonctionnel
- Calcul automatique des coûts
- Transactions traçables

---

#### 6. Intégrer Stripe (Paiements & Abonnements)

**Emplacement**: `backend/app/Modules/Billing/`

**Tâches**:
- [ ] Configurer Laravel Cashier:
  ```bash
  php artisan cashier:install
  ```

- [ ] Configurer les clés Stripe dans `.env`:
  ```bash
  STRIPE_KEY=pk_test_xxx
  STRIPE_SECRET=sk_test_xxx
  STRIPE_WEBHOOK_SECRET=whsec_xxx
  ```

- [ ] Créer le PaymentService:
  ```php
  // app/Services/PaymentService.php
  class PaymentService
  {
      public function createStripeCustomer(Tenant $tenant): string;
      public function createSubscription(Tenant $tenant, string $priceId, string $paymentMethodId): Subscription;
      public function cancelSubscription(Tenant $tenant, bool $atPeriodEnd = true): Subscription;
      public function handleWebhook(array $payload): void;
      protected function handleInvoicePaymentSucceeded(array $invoice): void;
      protected function handleSubscriptionDeleted(array $stripeSubscription): void;
  }
  ```

- [ ] Créer les contrôleurs de facturation:
  ```php
  // app/Modules/Billing/Controllers/BillingController.php
  // - getSubscription()
  // - createSubscription()
  // - cancelSubscription()
  // - getInvoices()
  // - getCreditPackages()
  // - purchaseCredits()
  // - stripeWebhook()
  ```

- [ ] Créer les routes de facturation:
  ```php
  Route::middleware(['auth:sanctum', 'tenant'])->prefix('billing')->group(function () {
      Route::get('/subscription', [BillingController::class, 'getSubscription']);
      Route::post('/subscription', [BillingController::class, 'createSubscription']);
      Route::post('/subscription/cancel', [BillingController::class, 'cancelSubscription']);
      Route::get('/invoices', [BillingController::class, 'getInvoices']);
      Route::get('/credit-packages', [BillingController::class, 'getCreditPackages']);
      Route::post('/purchase-credits', [BillingController::class, 'purchaseCredits']);
      Route::post('/webhook/stripe', [BillingController::class, 'stripeWebhook']);
  });
  ```

- [ ] Configurer le webhook Stripe:
  ```bash
  # Tester le webhook en local avec Stripe CLI
  stripe listen --forward-to localhost:8000/api/v1/billing/webhook/stripe
  ```

**Livrables**:
- Intégration Stripe fonctionnelle
- Abonnements créés
- Webhooks gérés
- Facturation automatique

---

#### 7. Implémenter l'Intégration des Services IA

**Emplacement**: `backend/app/Modules/AI/`

**Tâches**:
- [ ] Configurer les URLs des services IA:
  ```php
  // config/services.php
  'ai' => [
      'text_gen_url' => env('TEXT_GEN_URL', 'http://localhost:8001'),
      'image_gen_url' => env('IMAGE_GEN_URL', 'http://localhost:8002'),
      'video_gen_url' => env('VIDEO_GEN_URL', 'http://localhost:8003'),
      'voice_gen_url' => env('VOICE_GEN_URL', 'http://localhost:8004'),
      'prompt_gen_url' => env('PROMPT_GEN_URL', 'http://localhost:8005'),
      'timeout' => env('AI_TIMEOUT', 120),
      'retries' => env('AI_RETRIES', 3),
  ],
  ```

- [ ] Créer l'AIService:
  ```php
  // app/Services/AIService.php
  class AIService
  {
      protected CreditService $creditService;
      protected array $serviceUrls;

      public function generateText(User $user, array $data): array;
      public function generateImage(User $user, array $data): array;
      public function generateVideo(User $user, array $data): array;
      public function generateVoice(User $user, array $data): array;
      protected function calculateCredits(string $type, array $data): int;
      protected function callService(string $serviceUrl, string $endpoint, array $payload): array;
  }
  ```

- [ ] Créer les contrôleurs IA:
  ```php
  // app/Modules/AI/Controllers/AIController.php
  // - generateText()
  // - generateImage()
  // - generateVideo()
  // - generateVoice()
  // - getGenerationStatus()
  ```

- [ ] Créer les Jobs pour génération asynchrone:
  ```php
  // app/Jobs/GenerateVideo.php
  class GenerateVideo implements ShouldQueue
  {
      use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

      public function __construct(
          protected User $user,
          protected array $data,
          protected GeneratedContent $content
      ) {}

      public function handle(): void
      {
          // Call video-gen service
      }
  }
  ```

- [ ] Créer les routes IA:
  ```php
  Route::middleware(['auth:sanctum', 'tenant', 'checkcredits'])->prefix('ai')->group(function () {
      Route::post('/generate/text', [AIController::class, 'generateText']);
      Route::post('/generate/image', [AIController::class, 'generateImage']);
      Route::post('/generate/video', [AIController::class, 'generateVideo']);
      Route::post('/generate/voice', [AIController::class, 'generateVoice']);
      Route::get('/generations/{id}/status', [AIController::class, 'getGenerationStatus']);
  });
  ```

**Livrables**:
- Intégration des 5 services IA
- Génération synchrone et asynchrone
- Gestion d'erreurs robuste

---

#### 8. Implémenter le Service de Design System

**Emplacement**: `backend/app/Modules/DesignSystems/`

**Tâches**:
- [ ] Créer le DesignSystemService:
  ```php
  // app/Services/DesignSystemService.php
  class DesignSystemService
  {
      protected CreditService $creditService;
      protected string $promptGenServiceUrl;

      public function generateFromPrompt(Tenant $tenant, User $user, array $data): array;
      protected function callPromptGenService(DesignSystemGeneration $generation): void;
      protected function updateDesignSystemFromGeneration(DesignSystemGeneration $generation): void;
      public function getDesignSystems(Tenant $tenant, array $filters = []): Collection;
      public function getDesignSystem(Tenant $tenant, int $id): DesignSystem;
      public function updateDesignSystem(Tenant $tenant, int $id, array $data): DesignSystem;
      public function activateDesignSystem(Tenant $tenant, int $id): void;
      public function deleteDesignSystem(Tenant $tenant, int $id): void;
  }
  ```

- [ ] Créer les contrôleurs de Design System:
  ```php
  // app/Modules/DesignSystems/Controllers/DesignSystemController.php
  // - index()
  // - show()
  // - generate()
  // - update()
  // - activate()
  // - delete()
  // - getGenerationStatus()
  ```

- [ ] Créer les routes de Design System:
  ```php
  Route::middleware(['auth:sanctum', 'tenant'])->prefix('design-systems')->group(function () {
      Route::get('/', [DesignSystemController::class, 'index']);
      Route::post('/', [DesignSystemController::class, 'create']);
      Route::get('/{id}', [DesignSystemController::class, 'show']);
      Route::post('/generate', [DesignSystemController::class, 'generate']);
      Route::put('/{id}', [DesignSystemController::class, 'update']);
      Route::post('/{id}/activate', [DesignSystemController::class, 'activate']);
      Route::delete('/{id}', [DesignSystemController::class, 'delete']);
      Route::get('/generations/{id}/status', [DesignSystemController::class, 'getGenerationStatus']);
  });
  ```

**Livrables**:
- Service Design System intégré
- Génération via prompt-gen
- Activation et gestion des designs

---

#### 9. Créer les Contrôleurs de Campagnes

**Emplacement**: `backend/app/Modules/Campaigns/`

**Tâches**:
- [ ] Créer le CampaignService:
  ```php
  // app/Services/CampaignService.php
  class CampaignService
  {
      public function getCampaigns(Tenant $tenant, array $filters = []): LengthAwarePaginator;
      public function getCampaign(Tenant $tenant, int $id): Campaign;
      public function createCampaign(Tenant $tenant, int $userId, array $data): Campaign;
      public function updateCampaign(Tenant $tenant, int $id, array $data): Campaign;
      public function deleteCampaign(Tenant $tenant, int $id): void;
      public function generateContent(Tenant $tenant, int $campaignId, array $data): array;
  }
  ```

- [ ] Créer les contrôleurs:
  ```php
  // app/Modules/Campaigns/Controllers/CampaignController.php
  // - index()
  // - show()
  // - create()
  // - update()
  // - delete()
  // - generateContent()
  ```

**Livrables**:
- CRUD campagnes fonctionnel
- Génération de contenu pour campagnes

---

### 🟡 HAUTE - Phase 2: API & Tests

#### 10. Documenter l'API avec OpenAPI/Swagger

**Emplacement**: `backend/`

**Tâches**:
- [ ] Installer un package de documentation Laravel:
  ```bash
  composer require darkaonline/l5-swagger
  ```

- [ ] Configurer Swagger:
  ```bash
  php artisan vendor:publish --provider="L5Swagger\L5SwaggerServiceProvider"
  ```

- [ ] Ajouter les annotations PHPDoc aux contrôleurs:
  ```php
  /**
   * @OA\Post(
   *     path="/api/v1/ai/generate/text",
   *     summary="Generate text content",
   *     @OA\RequestBody(
   *         required=true,
   *         @OA\JsonContent(
   *             required={"prompt"},
   *             @OA\Property(property="prompt", type="string", example="Generate a marketing email")
   *         )
   *     ),
   *     @OA\Response(response="200", description="Success")
   * )
   */
  public function generateText(Request $request)
  {
      // ...
  }
  ```

- [ ] Générer la documentation:
  ```bash
  php artisan l5-swagger:generate
  ```

**Livrables**:
- Documentation Swagger accessible
- Tous les endpoints documentés

---

#### 11. Créer les Tests Backend

**Emplacement**: `backend/tests/`

**Tâches**:
- [ ] Créer les tests unitaires:
  ```php
  // tests/Unit/CreditServiceTest.php
  class CreditServiceTest extends TestCase
  {
      public function test_has_credits()
      {
          $user = User::factory()->create(['credits_balance' => 100]);
          $service = app(CreditService::class);

          $this->assertTrue($service->hasCredits($user, 50));
          $this->assertFalse($service->hasCredits($user, 150));
      }

      public function test_deduct_credits()
      {
          // ...
      }
  }
  ```

- [ ] Créer les tests d'intégration:
  ```php
  // tests/Feature/Auth/AuthenticatedUserTest.php
  class AuthenticatedUserTest extends TestCase
  {
      public function test_user_can_login()
      {
          $user = User::factory()->create();

          $response = $this->postJson('/api/v1/auth/login', [
              'email' => $user->email,
              'password' => 'password',
          ]);

          $response->assertStatus(200)
                     ->assertJsonPath('data.user.email', $user->email)
                     ->assertJsonPath('data.token', fn($token) => !empty($token));
      }
  }
  ```

- [ ] Viser 80%+ de couverture

**Livrables**:
- Tests backend complets
- Coverage > 80%

---

### 🟢 NORMALE - Phase 3: Optimisation & Déploiement

#### 12. Configurer le Cache Redis

**Emplacement**: `backend/config/`

**Tâches**:
- [ ] Configurer Redis dans `.env`:
  ```bash
  REDIS_HOST=127.0.0.1
  REDIS_PASSWORD=null
  REDIS_PORT=6379
  ```

- [ ] Configurer le cache Laravel:
  ```php
  // config/cache.php
  'default' => env('CACHE_DRIVER', 'redis'),
  'stores' => [
      'redis' => [
          'driver' => 'redis',
          'connection' => 'cache',
      ],
  ],
  ```

- [ ] Implémenter le caching des réponses IA:
  ```php
  // Cache la génération pendant 24h
  $result = Cache::remember("ai:{$type}:{$hash}", 86400, function () use ($serviceUrl, $payload) {
      return $this->callService($serviceUrl, $payload);
  });
  ```

**Livrables**:
- Cache Redis configuré
- Réponses IA mises en cache

---

#### 13. Préparer le Déploiement

**Emplacement**: `backend/`

**Tâches**:
- [ ] Créer le Dockerfile:
  ```dockerfile
  FROM php:8.2-fpm
  # Install dependencies
  # Copy project
  # Configure Laravel
  CMD ["php-fpm"]
  ```

- [ ] Créer docker-compose.yml:
  ```yaml
  version: '3.8'
  services:
    backend:
      build: ./backend
      ports:
        - "8000:8000"
      environment:
        - DB_HOST=postgres
        - REDIS_HOST=redis
      depends_on:
        - postgres
        - redis
  ```

- [ ] Créer les scripts de déploiement:
  ```bash
  # deploy.sh
  #!/bin/bash
  php artisan migrate --force
  php artisan config:cache
  php artisan route:cache
  php artisan view:cache
  ```

**Livrables**:
- Dockerfile créé
- docker-compose prêt
- Scripts de déploiement

---

#### 14. Monitoring & Logging

**Emplacement**: `backend/`

**Tâches**:
- [ ] Configurer les logs Laravel:
  ```php
  // config/logging.php
  'channels' => [
      'daily' => [
          'driver' => 'daily',
          'path' => storage_path('logs/laravel.log'),
          'level' => 'debug',
          'days' => 14,
      ],
  ],
  ```

- [ ] Intégrarer Sentry pour error tracking:
  ```bash
  composer require sentry/sentry-laravel
  ```

- [ ] Créer un dashboard de monitoring (Grafana/Prometheus)

**Livrables**:
- Logs configurés
- Error tracking en place
- Dashboard monitoring

---

## 🔧 Responsabilités Uniques (Ne Pas Chevaucher)

### ✅ CE QUE BELAL DOIT FAIRE

- Développer le backend Laravel complet
- Créer et gérer la base de données PostgreSQL
- Implémenter l'authentification et multi-tenancy
- Intégrer Stripe pour les paiements
- Créer tous les services backend (CreditService, PaymentService, etc.)
- Intégrer les services IA d'Intissar
- Créer l'API RESTful
- Gérer le déploiement

### ❌ CE QUE BELAL NE DOIT PAS FAIRE

- **Ne pas** modifier les services IA FastAPI (c'est le travail d'Intissar)
- **Ne pas** implémenter la logique de génération IA
- **Ne pas** travailler sur le frontend Vue.js (sauf coordination)
- **Ne pas** modifier les modèles de machine learning
- **Ne pas** faire les tests d'intégration des services IA (c'est le travail de Salma)

---

## 📊 Indicateurs de Performance

### Objectifs

- ✅ Backend Laravel 100% fonctionnel
- ✅ Toutes les migrations créées et testées
- ✅ Authentification et multi-tenancy opérationnels
- ✅ Intégration Stripe avec webhooks
- ✅ Intégration des 5 services IA
- ✅ API RESTful documentée
- ✅ Tests backend avec > 80% de couverture
- ✅ Déploiement Docker fonctionnel

### Deadlines

- **Semaine 1-2**: Setup + Migrations + Modèles
- **Semaine 3-4**: Auth + Tenancy + Crédits
- **Semaine 5-6**: Stripe + Intégration IA
- **Semaine 7-8**: API + Tests + Documentation
- **Semaine 9-10**: Optimisation + Déploiement

---

## 🤝 Coordination avec l'Équipe

### Dépendances

**De Belal vers Intissar**:
- Coordonner les formats d'API des services IA
- Signaler les bugs dans les services
- Proposer des améliorations de performance

**De Belal vers Salma**:
- Fournir les endpoints API pour les tests
- Documenter les changements de format
- Recevoir les rapports de bugs

### Communication

- **Daily standup**: Synchoniser sur l'avancement
- **Slack**: Channel `#dev-backend` pour les questions techniques
- **GitHub Issues**: Suivi des bugs et features
- **Code Review**: Review le code de l'équipe

---

## 📚 Ressources

- [Architecture Backend Complète](../ARCHITECTURE_BACKEND_COMPLETE.md)
- [Documentation Laravel](https://laravel.com/docs/10.x)
- [Laravel Sanctum](https://laravel.com/docs/10.x/sanctum)
- [Laravel Cashier (Stripe)](https://laravel.com/docs/10.x/cashier)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)

---

**Version**: 1.0
**Date**: 5 Mai 2026
**Assigné**: Belal
**Statut**: 🚀 En cours
