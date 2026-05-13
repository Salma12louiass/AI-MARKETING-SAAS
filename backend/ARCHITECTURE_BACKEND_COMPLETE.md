# 🏗️ ARCHITECTURE BACKEND COMPLÈTE - AI MARKETING SAAS

## 📋 Table des Matières

1. [Vue d'Ensemble](#vue-densemble)
2. [Architecture Backend Laravel](#architecture-backend-laravel)
3. [Base de Données PostgreSQL](#base-de-données-postgresql)
4. [Modèles Eloquent](#modèles-eloquent)
5. [Contrôleurs API](#contrôleurs-api)
6. [Services Métier](#services-métier)
7. [Design System Generator](#design-system-generator)
8. [Gestion des Utilisateurs](#gestion-des-utilisateurs)
9. [Gestion des Paiements](#gestion-des-paiements)
10. [Intégration Services IA](#intégration-services-ia)
11. [Architecture Décisionnelle](#architecture-décisionnelle)

---

## 🎯 Vue d'Ensemble

### Mission

Fournir une plateforme SaaS multi-tenant de génération de contenu marketing par IA, avec une architecture flexible, scalable et maintenable.

### Architecture Globale

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (Vue.js 3 / Nuxt 3)            │
│                  Interface utilisateur responsive            │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│              Backend Laravel 10 (API Gateway)               │
│              Auth + Business Logic + Orchestration          │
└─────────────────────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────┼─────────────────────┐
        ↓                     ↓                     ↓
┌──────────────┐    ┌─────────────────┐    ┌──────────────┐
│  PostgreSQL  │    │      Redis      │    │    MinIO     │
│  (Données)   │    │  (Cache/Queue)  │    │  (Stockage)  │
└──────────────┘    └─────────────────┘    └──────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    Services IA FastAPI                       │
│  text-gen │ image-gen │ video-gen │ voice-gen │ prompt-gen │
└─────────────────────────────────────────────────────────────┘
```

### Technologies Principales

- **Backend**: Laravel 10 (PHP 8.2+)
- **Base de données**: PostgreSQL 15+
- **Cache/Queue**: Redis 7+
- **Stockage**: MinIO (S3-compatible)
- **Services IA**: FastAPI (Python 3.11+)
- **Paiements**: Stripe
- **Monitoring**: Prometheus + Grafana
- **Logs**: ELK Stack

---

## 🏗️ Architecture Backend Laravel

### Structure Modulaire

```
app/
├── Modules/
│   ├── Auth/
│   │   ├── Controllers/
│   │   ├── Models/
│   │   ├── Services/
│   │   ├── Requests/
│   │   ├── Resources/
│   │   └── Routes/
│   │
│   ├── Users/
│   │   ├── Controllers/
│   │   ├── Models/
│   │   ├── Services/
│   │   ├── Requests/
│   │   ├── Resources/
│   │   └── Routes/
│   │
│   ├── Tenants/
│   │   ├── Controllers/
│   │   ├── Models/
│   │   ├── Services/
│   │   ├── Requests/
│   │   ├── Resources/
│   │   └── Routes/
│   │
│   ├── Billing/
│   │   ├── Controllers/
│   │   ├── Models/
│   │   ├── Services/
│   │   ├── Requests/
│   │   ├── Resources/
│   │   └── Routes/
│   │
│   ├── Campaigns/
│   │   ├── Controllers/
│   │   ├── Models/
│   │   ├── Services/
│   │   ├── Requests/
│   │   ├── Resources/
│   │   └── Routes/
│   │
│   ├── Content/
│   │   ├── Controllers/
│   │   ├── Models/
│   │   ├── Services/
│   │   ├── Requests/
│   │   ├── Resources/
│   │   └── Routes/
│   │
│   ├── DesignSystems/
│   │   ├── Controllers/
│   │   ├── Models/
│   │   ├── Services/
│   │   ├── Requests/
│   │   ├── Resources/
│   │   └── Routes/
│   │
│   └── AI/
│       ├── Controllers/
│       ├── Services/
│       ├── Requests/
│       ├── Resources/
│       └── Routes/
│
├── Core/
│   ├── Traits/
│   │   ├── HasTenant.php
│   │   ├── HasCredits.php
│   │   └── Filterable.php
│   │
│   ├── Exceptions/
│   │   ├── InsufficientCreditsException.php
│   │   ├── TenantNotFoundException.php
│   │   └── AIServiceException.php
│   │
│   ├── Interfaces/
│   │   ├── AIProviderInterface.php
│   │   ├── PaymentGatewayInterface.php
│   │   └── CacheServiceInterface.php
│   │
│   └── Middleware/
│       ├── TenantMiddleware.php
│       ├── CheckCreditsMiddleware.php
│       └── RateLimitMiddleware.php
│
└── Services/
    ├── CreditService.php
    ├── PaymentService.php
    ├── DesignSystemService.php
    ├── AIService.php
    └── NotificationService.php
```

### Pattern Repository

```php
// App/Repositories/Contracts/BaseRepositoryInterface.php
interface BaseRepositoryInterface
{
    public function all(array $columns = ['*']);
    public function find(int $id, array $columns = ['*']);
    public function findBy(string $field, mixed $value);
    public function create(array $data);
    public function update(int $id, array $data);
    public function delete(int $id);
    public function with(array $relations);
    public function whereIn(string $field, array $values);
    public function whereBetween(string $field, array $values);
    public function paginate(int $perPage = 15);
}

// App/Repositories/Abstracts/BaseRepository.php
abstract class BaseRepository implements BaseRepositoryInterface
{
    protected Model $model;

    public function __construct(Model $model)
    {
        $this->model = $model;
    }

    public function all(array $columns = ['*']): Collection
    {
        return $this->model->all($columns);
    }

    public function find(int $id, array $columns = ['*']): ?Model
    {
        return $this->model->find($id, $columns);
    }

    // ... autres méthodes
}
```

---

## 🗄️ Base de Données PostgreSQL

### Schéma Complet

#### 1. Tables d'Authentification

```sql
-- Users
CREATE TABLE users (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(20),
    avatar_url VARCHAR(500),
    role VARCHAR(50) DEFAULT 'user',
    status VARCHAR(50) DEFAULT 'active',
    email_verified_at TIMESTAMP,
    last_login_at TIMESTAMP,
    credits_balance INT DEFAULT 0,
    credits_used INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP,
    CONSTRAINT fk_users_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
);

CREATE INDEX idx_users_tenant ON users(tenant_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_status ON users(status);

-- Password Reset Tokens
CREATE TABLE password_reset_tokens (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    email VARCHAR(255) NOT NULL,
    token VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL
);

CREATE INDEX idx_password_reset_email ON password_reset_tokens(email);
CREATE INDEX idx_password_reset_token ON password_reset_tokens(token);

-- Personal Access Tokens
CREATE TABLE personal_access_tokens (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tokenable_type VARCHAR(255) NOT NULL,
    tokenable_id BIGINT NOT NULL,
    name VARCHAR(255) NOT NULL,
    token VARCHAR(64) NOT NULL UNIQUE,
    abilities TEXT,
    last_used_at TIMESTAMP,
    expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_personal_tokens_tokenable ON personal_access_tokens(tokenable_type, tokenable_id);
CREATE INDEX idx_personal_tokens_token ON personal_access_tokens(token);
```

#### 2. Tables Multi-Tenancy

```sql
-- Tenants
CREATE TABLE tenants (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) UNIQUE NOT NULL,
    subdomain VARCHAR(100) UNIQUE,
    domain VARCHAR(255) UNIQUE,
    logo_url VARCHAR(500),
    industry VARCHAR(100),
    company_size VARCHAR(50),
    country VARCHAR(100),
    language VARCHAR(10) DEFAULT 'en',
    timezone VARCHAR(50) DEFAULT 'UTC',
    currency VARCHAR(10) DEFAULT 'USD',
    status VARCHAR(50) DEFAULT 'active',
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP
);

CREATE INDEX idx_tenants_slug ON tenants(slug);
CREATE INDEX idx_tenants_status ON tenants(status);
CREATE INDEX idx_tenants_subdomain ON tenants(subdomain);

-- Tenant Settings
CREATE TABLE tenant_settings (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    key VARCHAR(255) NOT NULL,
    value TEXT,
    type VARCHAR(50) DEFAULT 'string',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_tenant_settings_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    UNIQUE(tenant_id, key)
);

CREATE INDEX idx_tenant_settings_tenant ON tenant_settings(tenant_id);
```

#### 3. Tables de Facturation

```sql
-- Subscriptions
CREATE TABLE subscriptions (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    stripe_subscription_id VARCHAR(255) UNIQUE,
    stripe_price_id VARCHAR(255),
    stripe_customer_id VARCHAR(255),
    status VARCHAR(50) NOT NULL,
    plan_type VARCHAR(50) NOT NULL,
    credits_per_month INT NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'USD',
    trial_ends_at TIMESTAMP,
    starts_at TIMESTAMP NOT NULL,
    ends_at TIMESTAMP,
    cancel_at_period_end BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_subscriptions_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
);

CREATE INDEX idx_subscriptions_tenant ON subscriptions(tenant_id);
CREATE INDEX idx_subscriptions_status ON subscriptions(status);
CREATE INDEX idx_subscriptions_stripe_sub ON subscriptions(stripe_subscription_id);

-- Invoices
CREATE TABLE invoices (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    subscription_id BIGINT,
    stripe_invoice_id VARCHAR(255) UNIQUE,
    number VARCHAR(255) NOT NULL,
    status VARCHAR(50) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    tax DECIMAL(10, 2) DEFAULT 0,
    total DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'USD',
    due_date TIMESTAMP,
    paid_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_invoices_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    CONSTRAINT fk_invoices_subscription FOREIGN KEY (subscription_id) REFERENCES subscriptions(id)
);

CREATE INDEX idx_invoices_tenant ON invoices(tenant_id);
CREATE INDEX idx_invoices_status ON invoices(status);

-- Payment Methods
CREATE TABLE payment_methods (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    stripe_payment_method_id VARCHAR(255) NOT NULL UNIQUE,
    type VARCHAR(50) NOT NULL,
    brand VARCHAR(50),
    last4 VARCHAR(4),
    exp_month INT,
    exp_year INT,
    is_default BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_payment_methods_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
);

CREATE INDEX idx_payment_methods_tenant ON payment_methods(tenant_id);

-- Credit Transactions
CREATE TABLE credit_transactions (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    user_id BIGINT,
    type VARCHAR(50) NOT NULL,
    amount INT NOT NULL,
    balance_after INT NOT NULL,
    description TEXT,
    source_type VARCHAR(100),
    source_id BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_credit_transactions_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    CONSTRAINT fk_credit_transactions_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX idx_credit_transactions_tenant ON credit_transactions(tenant_id);
CREATE INDEX idx_credit_transactions_type ON credit_transactions(type);
CREATE INDEX idx_credit_transactions_created ON credit_transactions(created_at);
```

#### 4. Tables de Campagnes

```sql
-- Campaigns
CREATE TABLE campaigns (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    type VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'draft',
    goal TEXT,
    target_audience TEXT,
    budget DECIMAL(10, 2),
    start_date DATE,
    end_date DATE,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP,
    CONSTRAINT fk_campaigns_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    CONSTRAINT fk_campaigns_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_campaigns_tenant ON campaigns(tenant_id);
CREATE INDEX idx_campaigns_user ON campaigns(user_id);
CREATE INDEX idx_campaigns_status ON campaigns(status);
CREATE INDEX idx_campaigns_type ON campaigns(type);

-- Campaign Content
CREATE TABLE campaign_contents (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    campaign_id BIGINT NOT NULL,
    content_type VARCHAR(50) NOT NULL,
    title VARCHAR(255),
    body TEXT,
    media_urls TEXT[],
    platform VARCHAR(100),
    scheduled_at TIMESTAMP,
    status VARCHAR(50) DEFAULT 'pending',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_campaign_contents_campaign FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE CASCADE
);

CREATE INDEX idx_campaign_contents_campaign ON campaign_contents(campaign_id);
CREATE INDEX idx_campaign_contents_status ON campaign_contents(status);
CREATE INDEX idx_campaign_contents_scheduled ON campaign_contents(scheduled_at);
```

#### 5. Tables de Contenu Généré

```sql
-- Generated Content
CREATE TABLE generated_content (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    campaign_id BIGINT,
    type VARCHAR(50) NOT NULL,
    service VARCHAR(50) NOT NULL,
    model VARCHAR(255),
    prompt TEXT NOT NULL,
    result TEXT,
    result_url VARCHAR(500),
    metadata JSONB DEFAULT '{}',
    credits_used INT NOT NULL,
    generation_time_ms INT,
    status VARCHAR(50) DEFAULT 'completed',
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_generated_content_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    CONSTRAINT fk_generated_content_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_generated_content_campaign FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE SET NULL
);

CREATE INDEX idx_generated_content_tenant ON generated_content(tenant_id);
CREATE INDEX idx_generated_content_user ON generated_content(user_id);
CREATE INDEX idx_generated_content_type ON generated_content(type);
CREATE INDEX idx_generated_content_service ON generated_content(service);
CREATE INDEX idx_generated_content_created ON generated_content(created_at);

-- Content Templates
CREATE TABLE content_templates (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    type VARCHAR(50) NOT NULL,
    category VARCHAR(100),
    prompt_template TEXT NOT NULL,
    variables JSONB DEFAULT '{}',
    settings JSONB DEFAULT '{}',
    is_public BOOLEAN DEFAULT FALSE,
    usage_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_content_templates_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
);

CREATE INDEX idx_content_templates_tenant ON content_templates(tenant_id);
CREATE INDEX idx_content_templates_type ON content_templates(type);
CREATE INDEX idx_content_templates_category ON content_templates(category);
```

#### 6. Tables de Design System

```sql
-- Design Systems
CREATE TABLE design_systems (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    brand_name VARCHAR(255),
    industry VARCHAR(100),
    target_audience TEXT,
    brand_values TEXT[],
    brand_personality JSONB,
    color_palette JSONB,
    typography JSONB,
    voice_guidelines TEXT,
    tone_guidelines TEXT,
    visual_style JSONB,
    logo_url VARCHAR(500),
    generated_from_prompt TEXT,
    metadata JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_design_systems_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    CONSTRAINT fk_design_systems_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_design_systems_tenant ON design_systems(tenant_id);
CREATE INDEX idx_design_systems_user ON design_systems(user_id);
CREATE INDEX idx_design_systems_active ON design_systems(is_active);

-- Design System Generations
CREATE TABLE design_system_generations (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    design_system_id BIGINT,
    prompt TEXT NOT NULL,
    generation_data JSONB,
    status VARCHAR(50) DEFAULT 'pending',
    error_message TEXT,
    credits_used INT NOT NULL,
    generation_time_ms INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_design_gen_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    CONSTRAINT fk_design_gen_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_design_gen_system FOREIGN KEY (design_system_id) REFERENCES design_systems(id) ON DELETE SET NULL
);

CREATE INDEX idx_design_gen_tenant ON design_system_generations(tenant_id);
CREATE INDEX idx_design_gen_status ON design_system_generations(status);
```

#### 7. Tables d'Analytics

```sql
-- Analytics Events
CREATE TABLE analytics_events (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    user_id BIGINT,
    event_type VARCHAR(100) NOT NULL,
    event_name VARCHAR(255) NOT NULL,
    properties JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_analytics_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
);

CREATE INDEX idx_analytics_tenant ON analytics_events(tenant_id);
CREATE INDEX idx_analytics_type ON analytics_events(event_type);
CREATE INDEX idx_analytics_created ON analytics_events(created_at);

-- Usage Statistics
CREATE TABLE usage_statistics (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    tenant_id BIGINT NOT NULL,
    date DATE NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value INT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_usage_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    UNIQUE(tenant_id, date, metric_name)
);

CREATE INDEX idx_usage_tenant_date ON usage_statistics(tenant_id, date);
CREATE INDEX idx_usage_metric ON usage_statistics(metric_name);
```

#### 8. Tables de Configuration

```sql
-- System Settings
CREATE TABLE system_settings (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    key VARCHAR(255) NOT NULL UNIQUE,
    value TEXT,
    type VARCHAR(50) DEFAULT 'string',
    category VARCHAR(100),
    description TEXT,
    is_public BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_system_settings_category ON system_settings(category);
CREATE INDEX idx_system_settings_key ON system_settings(key);

-- AI Services Configuration
CREATE TABLE ai_service_configs (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    service_name VARCHAR(100) NOT NULL UNIQUE,
    base_url VARCHAR(255) NOT NULL,
    api_key VARCHAR(255),
    timeout INT DEFAULT 30,
    max_retries INT DEFAULT 3,
    is_enabled BOOLEAN DEFAULT TRUE,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_ai_services_name ON ai_service_configs(service_name);
CREATE INDEX idx_ai_services_enabled ON ai_service_configs(is_enabled);

-- Credit Packages
CREATE TABLE credit_packages (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    credits INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'USD',
    stripe_price_id VARCHAR(255) UNIQUE,
    is_active BOOLEAN DEFAULT TRUE,
    sort_order INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_credit_packages_active ON credit_packages(is_active);
```

---

## 📊 Modèles Eloquent

### User Model

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\SoftDeletes;
use Illuminate\Foundation\Auth\User as Authenticatable;
use Illuminate\Notifications\Notifiable;
use Laravel\Sanctum\HasApiTokens;
use App\Core\Traits\HasTenant;
use App\Core\Traits\HasCredits;

class User extends Authenticatable
{
    use HasApiTokens, HasFactory, Notifiable, SoftDeletes, HasTenant, HasCredits;

    protected $fillable = [
        'tenant_id',
        'email',
        'password',
        'first_name',
        'last_name',
        'phone',
        'avatar_url',
        'role',
        'status',
        'credits_balance',
        'credits_used',
    ];

    protected $hidden = [
        'password',
        'remember_token',
    ];

    protected $casts = [
        'email_verified_at' => 'datetime',
        'last_login_at' => 'datetime',
        'credits_balance' => 'integer',
        'credits_used' => 'integer',
    ];

    // Relations
    public function tenant()
    {
        return $this->belongsTo(Tenant::class);
    }

    public function campaigns()
    {
        return $this->hasMany(Campaign::class);
    }

    public function generatedContent()
    {
        return $this->hasMany(GeneratedContent::class);
    }

    public function designSystems()
    {
        return $this->hasMany(DesignSystem::class);
    }

    public function creditTransactions()
    {
        return $this->hasMany(CreditTransaction::class);
    }

    // Scopes
    public function scopeActive($query)
    {
        return $query->where('status', 'active');
    }

    public function scopeAdmin($query)
    {
        return $query->where('role', 'admin');
    }

    public function scopeByTenant($query, $tenantId)
    {
        return $query->where('tenant_id', $tenantId);
    }

    // Methods
    public function isAdmin(): bool
    {
        return $this->role === 'admin';
    }

    public function isSuperAdmin(): bool
    {
        return $this->role === 'super_admin';
    }

    public function fullName(): string
    {
        return trim("{$this->first_name} {$this->last_name}");
    }

    public function hasCredits(int $amount): bool
    {
        return $this->credits_balance >= $amount;
    }
}
```

### Tenant Model

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\SoftDeletes;
use Illuminate\Database\Eloquent\Model;

class Tenant extends Model
{
    use SoftDeletes, HasFactory;

    protected $fillable = [
        'name',
        'slug',
        'subdomain',
        'domain',
        'logo_url',
        'industry',
        'company_size',
        'country',
        'language',
        'timezone',
        'currency',
        'status',
        'settings',
    ];

    protected $casts = [
        'settings' => 'array',
    ];

    // Relations
    public function users()
    {
        return $this->hasMany(User::class);
    }

    public function subscription()
    {
        return $this->hasOne(Subscription::class)->latestOfMany();
    }

    public function invoices()
    {
        return $this->hasMany(Invoice::class);
    }

    public function paymentMethods()
    {
        return $this->hasMany(PaymentMethod::class);
    }

    public function campaigns()
    {
        return $this->hasMany(Campaign::class);
    }

    public function designSystems()
    {
        return $this->hasMany(DesignSystem::class);
    }

    public function creditTransactions()
    {
        return $this->hasMany(CreditTransaction::class);
    }

    public function settings()
    {
        return $this->hasMany(TenantSetting::class);
    }

    // Scopes
    public function scopeActive($query)
    {
        return $query->where('status', 'active');
    }

    // Methods
    public function getSetting(string $key, $default = null)
    {
        return $this->settings()
            ->where('key', $key)
            ->value('value') ?? $default;
    }

    public function setSetting(string $key, $value): void
    {
        $this->settings()->updateOrCreate(
            ['key' => $key],
            ['value' => $value]
        );
    }

    public function isActive(): bool
    {
        return $this->status === 'active';
    }

    public function hasActiveSubscription(): bool
    {
        return $this->subscription && $this->subscription->isActive();
    }
}
```

### Subscription Model

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Subscription extends Model
{
    use HasFactory;

    protected $fillable = [
        'tenant_id',
        'stripe_subscription_id',
        'stripe_price_id',
        'stripe_customer_id',
        'status',
        'plan_type',
        'credits_per_month',
        'amount',
        'currency',
        'trial_ends_at',
        'starts_at',
        'ends_at',
        'cancel_at_period_end',
    ];

    protected $casts = [
        'trial_ends_at' => 'datetime',
        'starts_at' => 'datetime',
        'ends_at' => 'datetime',
        'amount' => 'decimal:2',
    ];

    // Relations
    public function tenant()
    {
        return $this->belongsTo(Tenant::class);
    }

    public function invoices()
    {
        return $this->hasMany(Invoice::class);
    }

    // Scopes
    public function scopeActive($query)
    {
        return $query->where('status', 'active');
    }

    // Methods
    public function isActive(): bool
    {
        return $this->status === 'active' &&
               (!$this->ends_at || $this->ends_at->isFuture());
    }

    public function isOnTrial(): bool
    {
        return $this->trial_ends_at && $this->trial_ends_at->isFuture();
    }

    public function isCanceled(): bool
    {
        return $this->cancel_at_period_end === true;
    }

    public function onGracePeriod(): bool
    {
        return $this->ends_at && $this->ends_at->isFuture();
    }
}
```

### Campaign Model

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\SoftDeletes;
use Illuminate\Database\Eloquent\Model;

class Campaign extends Model
{
    use SoftDeletes, HasFactory;

    protected $fillable = [
        'tenant_id',
        'user_id',
        'name',
        'description',
        'type',
        'status',
        'goal',
        'target_audience',
        'budget',
        'start_date',
        'end_date',
        'settings',
    ];

    protected $casts = [
        'start_date' => 'date',
        'end_date' => 'date',
        'budget' => 'decimal:2',
        'settings' => 'array',
    ];

    // Relations
    public function tenant()
    {
        return $this->belongsTo(Tenant::class);
    }

    public function user()
    {
        return $this->belongsTo(User::class);
    }

    public function contents()
    {
        return $this->hasMany(CampaignContent::class);
    }

    public function generatedContent()
    {
        return $this->hasMany(GeneratedContent::class);
    }

    // Scopes
    public function scopeActive($query)
    {
        return $query->where('status', 'active');
    }

    public function scopeByType($query, string $type)
    {
        return $query->where('type', $type);
    }

    public function scopeByTenant($query, int $tenantId)
    {
        return $query->where('tenant_id', $tenantId);
    }

    // Methods
    public function isActive(): bool
    {
        return $this->status === 'active';
    }

    public function isScheduled(): bool
    {
        return $this->status === 'scheduled';
    }
}
```

### GeneratedContent Model

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class GeneratedContent extends Model
{
    use HasFactory;

    protected $fillable = [
        'tenant_id',
        'user_id',
        'campaign_id',
        'type',
        'service',
        'model',
        'prompt',
        'result',
        'result_url',
        'metadata',
        'credits_used',
        'generation_time_ms',
        'status',
        'error_message',
    ];

    protected $casts = [
        'metadata' => 'array',
        'credits_used' => 'integer',
        'generation_time_ms' => 'integer',
    ];

    // Relations
    public function tenant()
    {
        return $this->belongsTo(Tenant::class);
    }

    public function user()
    {
        return $this->belongsTo(User::class);
    }

    public function campaign()
    {
        return $this->belongsTo(Campaign::class);
    }

    // Scopes
    public function scopeByType($query, string $type)
    {
        return $query->where('type', $type);
    }

    public function scopeByService($query, string $service)
    {
        return $query->where('service', $service);
    }

    public function scopeByTenant($query, int $tenantId)
    {
        return $query->where('tenant_id', $tenantId);
    }

    public function scopeCompleted($query)
    {
        return $query->where('status', 'completed');
    }

    public function scopeFailed($query)
    {
        return $query->where('status', 'failed');
    }

    // Methods
    public function isCompleted(): bool
    {
        return $this->status === 'completed';
    }

    public function isFailed(): bool
    {
        return $this->status === 'failed';
    }

    public function isProcessing(): bool
    {
        return $this->status === 'processing';
    }
}
```

### DesignSystem Model

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class DesignSystem extends Model
{
    use HasFactory;

    protected $fillable = [
        'tenant_id',
        'user_id',
        'name',
        'description',
        'brand_name',
        'industry',
        'target_audience',
        'brand_values',
        'brand_personality',
        'color_palette',
        'typography',
        'voice_guidelines',
        'tone_guidelines',
        'visual_style',
        'logo_url',
        'generated_from_prompt',
        'metadata',
        'is_active',
    ];

    protected $casts = [
        'brand_values' => 'array',
        'brand_personality' => 'array',
        'color_palette' => 'array',
        'typography' => 'array',
        'visual_style' => 'array',
        'metadata' => 'array',
        'is_active' => 'boolean',
    ];

    // Relations
    public function tenant()
    {
        return $this->belongsTo(Tenant::class);
    }

    public function user()
    {
        return $this->belongsTo(User::class);
    }

    public function generations()
    {
        return $this->hasMany(DesignSystemGeneration::class);
    }

    // Scopes
    public function scopeActive($query)
    {
        return $query->where('is_active', true);
    }

    public function scopeByTenant($query, int $tenantId)
    {
        return $query->where('tenant_id', $tenantId);
    }

    // Methods
    public function activate(): void
    {
        $this->update(['is_active' => true]);
    }

    public function deactivate(): void
    {
        $this->update(['is_active' => false]);
    }

    public function getPrimaryColor(): ?string
    {
        return $this->color_palette['primary'] ?? null;
    }

    public function getSecondaryColor(): ?string
    {
        return $this->color_palette['secondary'] ?? null;
    }
}
```

---

## 🎮 Contrôleurs API

### Auth Controller

```php
<?php

namespace App\Modules\Auth\Controllers;

use App\Http\Controllers\Controller;
use App\Modules\Auth\Requests\RegisterRequest;
use App\Modules\Auth\Requests\LoginRequest;
use App\Modules\Auth\Requests\ResetPasswordRequest;
use App\Modules\Auth\Services\AuthService;
use Illuminate\Http\JsonResponse;

class AuthController extends Controller
{
    protected AuthService $authService;

    public function __construct(AuthService $authService)
    {
        $this->authService = $authService;
    }

    /**
     * Register a new user
     *
     * @POST /api/v1/auth/register
     */
    public function register(RegisterRequest $request): JsonResponse
    {
        $result = $this->authService->register($request->validated());

        return response()->json([
            'success' => true,
            'data' => [
                'user' => $result['user'],
                'token' => $result['token'],
            ],
            'message' => 'User registered successfully'
        ], 201);
    }

    /**
     * Login user
     *
     * @POST /api/v1/auth/login
     */
    public function login(LoginRequest $request): JsonResponse
    {
        $result = $this->authService->login($request->validated());

        return response()->json([
            'success' => true,
            'data' => [
                'user' => $result['user'],
                'token' => $result['token'],
            ],
            'message' => 'Login successful'
        ]);
    }

    /**
     * Logout user
     *
     * @POST /api/v1/auth/logout
     */
    public function logout(): JsonResponse
    {
        $this->authService->logout();

        return response()->json([
            'success' => true,
            'message' => 'Logged out successfully'
        ]);
    }

    /**
     * Get authenticated user
     *
     * @GET /api/v1/auth/me
     */
    public function me(): JsonResponse
    {
        return response()->json([
            'success' => true,
            'data' => [
                'user' => auth()->user(),
            ]
        ]);
    }

    /**
     * Request password reset
     *
     * @POST /api/v1/auth/forgot-password
     */
    public function forgotPassword(ResetPasswordRequest $request): JsonResponse
    {
        $this->authService->sendResetLink($request->email);

        return response()->json([
            'success' => true,
            'message' => 'Reset link sent to your email'
        ]);
    }

    /**
     * Reset password
     *
     * @POST /api/v1/auth/reset-password
     */
    public function resetPassword(ResetPasswordRequest $request): JsonResponse
    {
        $this->authService->resetPassword($request->validated());

        return response()->json([
            'success' => true,
            'message' => 'Password reset successfully'
        ]);
    }
}
```

### Billing Controller

```php
<?php

namespace App\Modules\Billing\Controllers;

use App\Http\Controllers\Controller;
use App\Modules\Billing\Requests\CreateSubscriptionRequest;
use App\Modules\Billing\Requests\CancelSubscriptionRequest;
use App\Modules\Billing\Services\BillingService;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class BillingController extends Controller
{
    protected BillingService $billingService;

    public function __construct(BillingService $billingService)
    {
        $this->billingService = $billingService;
    }

    /**
     * Get subscription details
     *
     * @GET /api/v1/billing/subscription
     */
    public function getSubscription(): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $subscription = $this->billingService->getSubscription($tenant);

        return response()->json([
            'success' => true,
            'data' => [
                'subscription' => $subscription,
                'usage' => $this->billingService->getUsage($tenant),
            ]
        ]);
    }

    /**
     * Create subscription
     *
     * @POST /api/v1/billing/subscription
     */
    public function createSubscription(CreateSubscriptionRequest $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $subscription = $this->billingService->createSubscription(
            $tenant,
            $request->validated()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'subscription' => $subscription,
            ],
            'message' => 'Subscription created successfully'
        ], 201);
    }

    /**
     * Cancel subscription
     *
     * @POST /api/v1/billing/subscription/cancel
     */
    public function cancelSubscription(CancelSubscriptionRequest $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $subscription = $this->billingService->cancelSubscription(
            $tenant,
            $request->validated()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'subscription' => $subscription,
            ],
            'message' => 'Subscription cancelled successfully'
        ]);
    }

    /**
     * Get invoices
     *
     * @GET /api/v1/billing/invoices
     */
    public function getInvoices(Request $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $invoices = $this->billingService->getInvoices(
            $tenant,
            $request->get('per_page', 15)
        );

        return response()->json([
            'success' => true,
            'data' => [
                'invoices' => $invoices,
            ]
        ]);
    }

    /**
     * Get credit packages
     *
     * @GET /api/v1/billing/credit-packages
     */
    public function getCreditPackages(): JsonResponse
    {
        $packages = $this->billingService->getActiveCreditPackages();

        return response()->json([
            'success' => true,
            'data' => [
                'packages' => $packages,
            ]
        ]);
    }

    /**
     * Purchase credits
     *
     * @POST /api/v1/billing/purchase-credits
     */
    public function purchaseCredits(Request $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $result = $this->billingService->purchaseCredits(
            $tenant,
            $request->package_id,
            $request->payment_method_id
        );

        return response()->json([
            'success' => true,
            'data' => [
                'checkout_url' => $result['checkout_url'],
            ],
            'message' => 'Checkout session created'
        ]);
    }

    /**
     * Stripe webhook handler
     *
     * @POST /api/v1/billing/webhook/stripe
     */
    public function stripeWebhook(Request $request): JsonResponse
    {
        $this->billingService->handleStripeWebhook($request);

        return response()->json(['status' => 'success'], 200);
    }
}
```

### Campaign Controller

```php
<?php

namespace App\Modules\Campaigns\Controllers;

use App\Http\Controllers\Controller;
use App\Modules\Campaigns\Requests\CreateCampaignRequest;
use App\Modules\Campaigns\Requests\UpdateCampaignRequest;
use App\Modules\Campaigns\Services\CampaignService;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class CampaignController extends Controller
{
    protected CampaignService $campaignService;

    public function __construct(CampaignService $campaignService)
    {
        $this->campaignService = $campaignService;
    }

    /**
     * List campaigns
     *
     * @GET /api/v1/campaigns
     */
    public function index(Request $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $campaigns = $this->campaignService->getCampaigns(
            $tenant,
            $request->all()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'campaigns' => $campaigns,
            ]
        ]);
    }

    /**
     * Get campaign details
     *
     * @GET /api/v1/campaigns/{id}
     */
    public function show(int $id): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $campaign = $this->campaignService->getCampaign($tenant, $id);

        return response()->json([
            'success' => true,
            'data' => [
                'campaign' => $campaign,
            ]
        ]);
    }

    /**
     * Create campaign
     *
     * @POST /api/v1/campaigns
     */
    public function create(CreateCampaignRequest $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $campaign = $this->campaignService->createCampaign(
            $tenant,
            auth()->id(),
            $request->validated()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'campaign' => $campaign,
            ],
            'message' => 'Campaign created successfully'
        ], 201);
    }

    /**
     * Update campaign
     *
     * @PUT /api/v1/campaigns/{id}
     */
    public function update(int $id, UpdateCampaignRequest $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $campaign = $this->campaignService->updateCampaign(
            $tenant,
            $id,
            $request->validated()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'campaign' => $campaign,
            ],
            'message' => 'Campaign updated successfully'
        ]);
    }

    /**
     * Delete campaign
     *
     * @DELETE /api/v1/campaigns/{id}
     */
    public function delete(int $id): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $this->campaignService->deleteCampaign($tenant, $id);

        return response()->json([
            'success' => true,
            'message' => 'Campaign deleted successfully'
        ]);
    }

    /**
     * Generate content for campaign
     *
     * @POST /api/v1/campaigns/{id}/generate
     */
    public function generateContent(int $id, Request $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $result = $this->campaignService->generateContent(
            $tenant,
            $id,
            $request->all()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'content' => $result,
            ],
            'message' => 'Content generation started'
        ], 202);
    }
}
```

### DesignSystem Controller

```php
<?php

namespace App\Modules\DesignSystems\Controllers;

use App\Http\Controllers\Controller;
use App\Modules\DesignSystems\Requests\GenerateDesignSystemRequest;
use App\Modules\DesignSystems\Requests\UpdateDesignSystemRequest;
use App\Modules\DesignSystems\Services\DesignSystemService;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class DesignSystemController extends Controller
{
    protected DesignSystemService $designSystemService;

    public function __construct(DesignSystemService $designSystemService)
    {
        $this->designSystemService = $designSystemService;
    }

    /**
     * List design systems
     *
     * @GET /api/v1/design-systems
     */
    public function index(Request $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $designSystems = $this->designSystemService->getDesignSystems(
            $tenant,
            $request->all()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'design_systems' => $designSystems,
            ]
        ]);
    }

    /**
     * Get design system details
     *
     * @GET /api/v1/design-systems/{id}
     */
    public function show(int $id): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $designSystem = $this->designSystemService->getDesignSystem($tenant, $id);

        return response()->json([
            'success' => true,
            'data' => [
                'design_system' => $designSystem,
            ]
        ]);
    }

    /**
     * Generate design system from prompt
     *
     * @POST /api/v1/design-systems/generate
     */
    public function generate(GenerateDesignSystemRequest $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $result = $this->designSystemService->generateFromPrompt(
            $tenant,
            auth()->id(),
            $request->validated()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'design_system' => $result['design_system'],
                'generation' => $result['generation'],
            ],
            'message' => 'Design system generation started'
        ], 202);
    }

    /**
     * Update design system
     *
     * @PUT /api/v1/design-systems/{id}
     */
    public function update(int $id, UpdateDesignSystemRequest $request): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $designSystem = $this->designSystemService->updateDesignSystem(
            $tenant,
            $id,
            $request->validated()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'design_system' => $designSystem,
            ],
            'message' => 'Design system updated successfully'
        ]);
    }

    /**
     * Activate design system
     *
     * @POST /api/v1/design-systems/{id}/activate
     */
    public function activate(int $id): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $this->designSystemService->activateDesignSystem($tenant, $id);

        return response()->json([
            'success' => true,
            'message' => 'Design system activated successfully'
        ]);
    }

    /**
     * Delete design system
     *
     * @DELETE /api/v1/design-systems/{id}
     */
    public function delete(int $id): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $this->designSystemService->deleteDesignSystem($tenant, $id);

        return response()->json([
            'success' => true,
            'message' => 'Design system deleted successfully'
        ]);
    }

    /**
     * Get generation status
     *
     * @GET /api/v1/design-systems/generations/{id}/status
     */
    public function getGenerationStatus(int $id): JsonResponse
    {
        $tenant = auth()->user()->tenant;
        $status = $this->designSystemService->getGenerationStatus($tenant, $id);

        return response()->json([
            'success' => true,
            'data' => [
                'status' => $status,
            ]
        ]);
    }
}
```

### AI Content Generation Controller

```php
<?php

namespace App\Modules\AI\Controllers;

use App\Http\Controllers\Controller;
use App\Modules\AI\Requests\GenerateTextRequest;
use App\Modules\AI\Requests\GenerateImageRequest;
use App\Modules\AI\Requests\GenerateVideoRequest;
use App\Modules\AI\Requests\GenerateVoiceRequest;
use App\Modules\AI\Services\AIService;
use Illuminate\Http\JsonResponse;

class AIController extends Controller
{
    protected AIService $aiService;

    public function __construct(AIService $aiService)
    {
        $this->aiService = $aiService;
    }

    /**
     * Generate text content
     *
     * @POST /api/v1/ai/generate/text
     */
    public function generateText(GenerateTextRequest $request): JsonResponse
    {
        $user = auth()->user();

        $result = $this->aiService->generateText(
            $user,
            $request->validated()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'content' => $result['content'],
                'credits_used' => $result['credits_used'],
                'generation_time_ms' => $result['generation_time_ms'],
            ]
        ]);
    }

    /**
     * Generate image
     *
     * @POST /api/v1/ai/generate/image
     */
    public function generateImage(GenerateImageRequest $request): JsonResponse
    {
        $user = auth()->user();

        $result = $this->aiService->generateImage(
            $user,
            $request->validated()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'content' => $result['content'],
                'image_url' => $result['image_url'],
                'credits_used' => $result['credits_used'],
                'generation_time_ms' => $result['generation_time_ms'],
            ]
        ]);
    }

    /**
     * Generate video
     *
     * @POST /api/v1/ai/generate/video
     */
    public function generateVideo(GenerateVideoRequest $request): JsonResponse
    {
        $user = auth()->user();

        $result = $this->aiService->generateVideo(
            $user,
            $request->validated()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'content' => $result['content'],
                'video_url' => $result['video_url'],
                'credits_used' => $result['credits_used'],
                'generation_time_ms' => $result['generation_time_ms'],
            ]
        ], 202);
    }

    /**
     * Generate voice/audio
     *
     * @POST /api/v1/ai/generate/voice
     */
    public function generateVoice(GenerateVoiceRequest $request): JsonResponse
    {
        $user = auth()->user();

        $result = $this->aiService->generateVoice(
            $user,
            $request->validated()
        );

        return response()->json([
            'success' => true,
            'data' => [
                'content' => $result['content'],
                'audio_url' => $result['audio_url'],
                'credits_used' => $result['credits_used'],
                'generation_time_ms' => $result['generation_time_ms'],
            ]
        ]);
    }

    /**
     * Get generation status
     *
     * @GET /api/v1/ai/generations/{id}/status
     */
    public function getGenerationStatus(int $id): JsonResponse
    {
        $user = auth()->user();
        $status = $this->aiService->getGenerationStatus($user, $id);

        return response()->json([
            'success' => true,
            'data' => [
                'status' => $status,
            ]
        ]);
    }
}
```

---

## 🔧 Services Métier

### CreditService

```php
<?php

namespace App\Services;

use App\Models\User;
use App\Models\Tenant;
use App\Models\CreditTransaction;
use App\Core\Exceptions\InsufficientCreditsException;
use Illuminate\Support\Facades\DB;

class CreditService
{
    /**
     * Get user's credit balance
     */
    public function getBalance(User $user): int
    {
        return $user->credits_balance;
    }

    /**
     * Check if user has enough credits
     */
    public function hasCredits(User $user, int $amount): bool
    {
        return $this->getBalance($user) >= $amount;
    }

    /**
     * Deduct credits from user
     *
     * @throws InsufficientCreditsException
     */
    public function deductCredits(User $user, int $amount, string $description, array $metadata = []): CreditTransaction
    {
        if (!$this->hasCredits($user, $amount)) {
            throw new InsufficientCreditsException(
                "User does not have enough credits. Required: {$amount}, Available: {$this->getBalance($user)}"
            );
        }

        return DB::transaction(function () use ($user, $amount, $description, $metadata) {
            // Update user balance
            $user->decrement('credits_balance', $amount);
            $user->increment('credits_used', $amount);

            // Create transaction record
            $transaction = CreditTransaction::create([
                'tenant_id' => $user->tenant_id,
                'user_id' => $user->id,
                'type' => 'deduction',
                'amount' => -$amount,
                'balance_after' => $user->fresh()->credits_balance,
                'description' => $description,
                'metadata' => $metadata,
            ]);

            return $transaction;
        });
    }

    /**
     * Add credits to user
     */
    public function addCredits(User $user, int $amount, string $description, array $metadata = []): CreditTransaction
    {
        return DB::transaction(function () use ($user, $amount, $description, $metadata) {
            // Update user balance
            $user->increment('credits_balance', $amount);

            // Create transaction record
            $transaction = CreditTransaction::create([
                'tenant_id' => $user->tenant_id,
                'user_id' => $user->id,
                'type' => 'addition',
                'amount' => $amount,
                'balance_after' => $user->fresh()->credits_balance,
                'description' => $description,
                'metadata' => $metadata,
            ]);

            return $transaction;
        });
    }

    /**
     * Add credits to tenant (distributed to all users)
     */
    public function addCreditsToTenant(Tenant $tenant, int $amount, string $description): void
    {
        $users = $tenant->users;

        foreach ($users as $user) {
            $this->addCredits($user, $amount, $description, [
                'source_type' => 'tenant_credits',
                'tenant_id' => $tenant->id,
            ]);
        }
    }

    /**
     * Refund credits
     */
    public function refundCredits(User $user, int $amount, string $reason): CreditTransaction
    {
        return $this->addCredits($user, $amount, "Refund: {$reason}", [
            'source_type' => 'refund',
        ]);
    }

    /**
     * Get credit usage statistics
     */
    public function getUsageStats(User $user, int $days = 30): array
    {
        $startDate = now()->subDays($days);

        $transactions = CreditTransaction::where('user_id', $user->id)
            ->where('created_at', '>=', $startDate)
            ->get();

        return [
            'total_used' => $transactions->where('type', 'deduction')->sum('amount'),
            'total_added' => $transactions->where('type', 'addition')->sum('amount'),
            'transactions_count' => $transactions->count(),
            'by_type' => $transactions->groupBy('type')->map(function ($group) {
                return $group->sum('amount');
            }),
        ];
    }
}
```

### PaymentService

```php
<?php

namespace App\Services;

use App\Models\Tenant;
use App\Models\Subscription;
use App\Models\Invoice;
use App\Models\CreditPackage;
use Illuminate\Support\Facades\Log;
use Stripe\Stripe;
use Stripe\StripeClient;

class PaymentService
{
    protected StripeClient $stripe;

    public function __construct()
    {
        $this->stripe = new StripeClient(config('services.stripe.secret'));
    }

    /**
     * Create Stripe customer for tenant
     */
    public function createStripeCustomer(Tenant $tenant): string
    {
        $customer = $this->stripe->customers->create([
            'name' => $tenant->name,
            'email' => $tenant->users()->first()->email,
            'metadata' => [
                'tenant_id' => $tenant->id,
            ],
        ]);

        return $customer->id;
    }

    /**
     * Create subscription
     */
    public function createSubscription(Tenant $tenant, string $priceId, string $paymentMethodId): Subscription
    {
        // Ensure tenant has a Stripe customer
        if (!$tenant->stripe_customer_id) {
            $customerId = $this->createStripeCustomer($tenant);
            $tenant->update(['stripe_customer_id' => $customerId]);
        }

        // Attach payment method to customer
        $this->stripe->paymentMethods->retrieve($paymentMethodId)->attach([
            'customer' => $tenant->stripe_customer_id,
        ]);

        // Create subscription
        $stripeSubscription = $this->stripe->subscriptions->create([
            'customer' => $tenant->stripe_customer_id,
            'items' => [['price' => $priceId]],
            'default_payment_method' => $paymentMethodId,
            'expand' => ['latest_invoice.payment_intent'],
        ]);

        // Save subscription to database
        $subscription = Subscription::create([
            'tenant_id' => $tenant->id,
            'stripe_subscription_id' => $stripeSubscription->id,
            'stripe_price_id' => $priceId,
            'stripe_customer_id' => $tenant->stripe_customer_id,
            'status' => $stripeSubscription->status,
            'plan_type' => $this->getPlanTypeFromPrice($priceId),
            'credits_per_month' => $this->getCreditsFromPrice($priceId),
            'amount' => $stripeSubscription->items->data[0]->price->unit_amount / 100,
            'currency' => $stripeSubscription->currency,
            'starts_at' => now(),
            'ends_at' => $stripeSubscription->current_period_end ? \Carbon\Carbon::parse($stripeSubscription->current_period_end) : null,
        ]);

        return $subscription;
    }

    /**
     * Cancel subscription
     */
    public function cancelSubscription(Tenant $tenant, bool $atPeriodEnd = true): Subscription
    {
        $subscription = $tenant->subscription;

        $this->stripe->subscriptions->update(
            $subscription->stripe_subscription_id,
            ['cancel_at_period_end' => $atPeriodEnd]
        );

        $subscription->update(['cancel_at_period_end' => $atPeriodEnd]);

        return $subscription->fresh();
    }

    /**
     * Handle Stripe webhook
     */
    public function handleWebhook(array $payload): void
    {
        $eventType = $payload['type'];

        switch ($eventType) {
            case 'invoice.payment_succeeded':
                $this->handleInvoicePaymentSucceeded($payload['data']['object']);
                break;

            case 'invoice.payment_failed':
                $this->handleInvoicePaymentFailed($payload['data']['object']);
                break;

            case 'customer.subscription.deleted':
                $this->handleSubscriptionDeleted($payload['data']['object']);
                break;

            case 'checkout.session.completed':
                $this->handleCheckoutCompleted($payload['data']['object']);
                break;
        }
    }

    /**
     * Handle successful invoice payment
     */
    protected function handleInvoicePaymentSucceeded(array $invoice): void
    {
        $subscription = Subscription::where('stripe_subscription_id', $invoice['subscription'])->first();

        if ($subscription) {
            // Add credits to tenant
            $tenant = $subscription->tenant;
            $creditsToAdd = $subscription->credits_per_month;

            app(CreditService::class)->addCreditsToTenant(
                $tenant,
                $creditsToAdd,
                "Monthly subscription credits - {$invoice['number']}"
            );

            Log::info("Added {$creditsToAdd} credits to tenant {$tenant->id}");
        }
    }

    /**
     * Handle failed invoice payment
     */
    protected function handleInvoicePaymentFailed(array $invoice): void
    {
        $subscription = Subscription::where('stripe_subscription_id', $invoice['subscription'])->first();

        if ($subscription) {
            // Notify tenant about failed payment
            app(NotificationService::class)->notifyPaymentFailed($subscription->tenant);

            Log::warning("Payment failed for subscription {$subscription->id}");
        }
    }

    /**
     * Handle subscription deletion
     */
    protected function handleSubscriptionDeleted(array $stripeSubscription): void
    {
        $subscription = Subscription::where('stripe_subscription_id', $stripeSubscription['id'])->first();

        if ($subscription) {
            $subscription->update(['status' => 'canceled']);
        }
    }

    /**
     * Handle checkout completion (one-time purchases)
     */
    protected function handleCheckoutCompleted(array $session): void
    {
        if (isset($session['metadata']['credit_package_id'])) {
            $package = CreditPackage::find($session['metadata']['credit_package_id']);
            $tenant = Tenant::find($session['metadata']['tenant_id']);

            if ($package && $tenant) {
                app(CreditService::class)->addCreditsToTenant(
                    $tenant,
                    $package->credits,
                    "Purchased credit package: {$package->name}"
                );
            }
        }
    }

    /**
     * Get plan type from Stripe price ID
     */
    protected function getPlanTypeFromPrice(string $priceId): string
    {
        // Map price IDs to plan types
        return config('services.stripe.plans.' . $priceId . '.type', 'basic');
    }

    /**
     * Get credits amount from Stripe price ID
     */
    protected function getCreditsFromPrice(string $priceId): int
    {
        return config('services.stripe.plans.' . $priceId . '.credits', 100);
    }
}
```

### DesignSystemService

```php
<?php

namespace App\Services;

use App\Models\Tenant;
use App\Models\User;
use App\Models\DesignSystem;
use App\Models\DesignSystemGeneration;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

class DesignSystemService
{
    protected CreditService $creditService;
    protected string $promptGenServiceUrl;

    public function __construct(CreditService $creditService)
    {
        $this->creditService = $creditService;
        $this->promptGenServiceUrl = config('services.ai.prompt_gen_url');
    }

    /**
     * Generate design system from prompt
     */
    public function generateFromPrompt(Tenant $tenant, User $user, array $data): array
    {
        $creditsRequired = config('services.ai.credits.design_system_generation', 50);

        // Check credits
        if (!$this->creditService->hasCredits($user, $creditsRequired)) {
            throw new \Exception('Insufficient credits');
        }

        // Create generation record
        $generation = DesignSystemGeneration::create([
            'tenant_id' => $tenant->id,
            'user_id' => $user->id,
            'prompt' => $data['prompt'],
            'status' => 'pending',
            'credits_used' => $creditsRequired,
        ]);

        // Call prompt-gen service asynchronously
        $this->callPromptGenService($generation);

        // Create or update design system
        $designSystem = DesignSystem::updateOrCreate(
            [
                'tenant_id' => $tenant->id,
                'name' => $data['name'] ?? 'Generated Design System',
            ],
            [
                'user_id' => $user->id,
                'description' => $data['description'] ?? null,
                'generated_from_prompt' => $data['prompt'],
                'is_active' => true,
            ]
        );

        $generation->update(['design_system_id' => $designSystem->id]);

        return [
            'design_system' => $designSystem,
            'generation' => $generation,
        ];
    }

    /**
     * Call prompt-gen service
     */
    protected function callPromptGenService(DesignSystemGeneration $generation): void
    {
        try {
            $response = Http::timeout(30)->post("{$this->promptGenServiceUrl}/api/v1/generate/prompt", [
                'prompt' => $generation->prompt,
                'type' => 'design_system',
                'language' => 'en',
            ]);

            if ($response->successful()) {
                $data = $response->json();

                $generation->update([
                    'status' => 'completed',
                    'generation_data' => $data,
                    'generation_time_ms' => $data['generation_time_ms'] ?? null,
                ]);

                // Update design system with generated data
                $this->updateDesignSystemFromGeneration($generation);

                // Deduct credits
                $user = $generation->user;
                $this->creditService->deductCredits(
                    $user,
                    $generation->credits_used,
                    "Design system generation: {$generation->prompt}",
                    [
                        'source_type' => 'design_system_generation',
                        'generation_id' => $generation->id,
                    ]
                );

                Log::info("Design system generation completed: {$generation->id}");
            } else {
                throw new \Exception("Prompt-gen service error: {$response->status()}");
            }
        } catch (\Exception $e) {
            $generation->update([
                'status' => 'failed',
                'error_message' => $e->getMessage(),
            ]);

            Log::error("Design system generation failed: {$e->getMessage()}");

            throw $e;
        }
    }

    /**
     * Update design system with generated data
     */
    protected function updateDesignSystemFromGeneration(DesignSystemGeneration $generation): void
    {
        $designSystem = $generation->designSystem;
        $data = $generation->generation_data;

        $designSystem->update([
            'brand_name' => $data['brand_name'] ?? null,
            'industry' => $data['industry'] ?? null,
            'target_audience' => $data['target_audience'] ?? null,
            'brand_values' => $data['brand_values'] ?? [],
            'brand_personality' => $data['brand_personality'] ?? [],
            'color_palette' => $data['color_palette'] ?? [],
            'typography' => $data['typography'] ?? [],
            'voice_guidelines' => $data['voice_guidelines'] ?? null,
            'tone_guidelines' => $data['tone_guidelines'] ?? null,
            'visual_style' => $data['visual_style'] ?? [],
        ]);
    }

    /**
     * Get design systems for tenant
     */
    public function getDesignSystems(Tenant $tenant, array $filters = []): \Illuminate\Database\Eloquent\Collection
    {
        $query = DesignSystem::where('tenant_id', $tenant->id);

        if (isset($filters['is_active'])) {
            $query->where('is_active', $filters['is_active']);
        }

        return $query->latest()->get();
    }

    /**
     * Get design system by ID
     */
    public function getDesignSystem(Tenant $tenant, int $id): DesignSystem
    {
        return DesignSystem::where('tenant_id', $tenant->id)
            ->where('id', $id)
            ->firstOrFail();
    }

    /**
     * Update design system
     */
    public function updateDesignSystem(Tenant $tenant, int $id, array $data): DesignSystem
    {
        $designSystem = $this->getDesignSystem($tenant, $id);
        $designSystem->update($data);

        return $designSystem->fresh();
    }

    /**
     * Activate design system
     */
    public function activateDesignSystem(Tenant $tenant, int $id): void
    {
        // Deactivate all other design systems
        DesignSystem::where('tenant_id', $tenant->id)
            ->where('id', '!=', $id)
            ->update(['is_active' => false]);

        // Activate this one
        $designSystem = $this->getDesignSystem($tenant, $id);
        $designSystem->activate();
    }

    /**
     * Delete design system
     */
    public function deleteDesignSystem(Tenant $tenant, int $id): void
    {
        $designSystem = $this->getDesignSystem($tenant, $id);
        $designSystem->delete();
    }

    /**
     * Get generation status
     */
    public function getGenerationStatus(Tenant $tenant, int $generationId): array
    {
        $generation = DesignSystemGeneration::where('tenant_id', $tenant->id)
            ->where('id', $generationId)
            ->firstOrFail();

        return [
            'id' => $generation->id,
            'status' => $generation->status,
            'progress' => $this->calculateProgress($generation),
            'error_message' => $generation->error_message,
            'created_at' => $generation->created_at,
        ];
    }

    /**
     * Calculate generation progress
     */
    protected function calculateProgress(DesignSystemGeneration $generation): int
    {
        return match ($generation->status) {
            'completed' => 100,
            'failed' => 0,
            'processing' => 50,
            default => 0,
        };
    }
}
```

### AIService

```php
<?php

namespace App\Services;

use App\Models\User;
use App\Models\GeneratedContent;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

class AIService
{
    protected CreditService $creditService;
    protected array $serviceUrls;

    public function __construct(CreditService $creditService)
    {
        $this->creditService = $creditService;
        $this->serviceUrls = [
            'text-gen' => config('services.ai.text_gen_url'),
            'image-gen' => config('services.ai.image_gen_url'),
            'video-gen' => config('services.ai.video_gen_url'),
            'voice-gen' => config('services.ai.voice_gen_url'),
        ];
    }

    /**
     * Generate text content
     */
    public function generateText(User $user, array $data): array
    {
        $creditsRequired = $this->calculateCredits('text', $data);
        $serviceUrl = $this->serviceUrls['text-gen'];

        // Check credits
        if (!$this->creditService->hasCredits($user, $creditsRequired)) {
            throw new \Exception('Insufficient credits');
        }

        // Create content record
        $content = GeneratedContent::create([
            'tenant_id' => $user->tenant_id,
            'user_id' => $user->id,
            'type' => 'text',
            'service' => 'text-gen',
            'model' => $data['model'] ?? 'default',
            'prompt' => $data['prompt'],
            'status' => 'processing',
            'credits_used' => $creditsRequired,
        ]);

        // Call text-gen service
        $startTime = microtime(true);

        try {
            $response = Http::timeout(120)->post("{$serviceUrl}/api/v1/generate/text", [
                'prompt' => $data['prompt'],
                'model' => $data['model'] ?? 'phi-3-3.8b',
                'max_tokens' => $data['max_tokens'] ?? 500,
                'temperature' => $data['temperature'] ?? 0.7,
                'language' => $data['language'] ?? 'en',
            ]);

            $generationTimeMs = (int) ((microtime(true) - $startTime) * 1000);

            if ($response->successful()) {
                $result = $response->json();

                $content->update([
                    'result' => $result['text'],
                    'metadata' => [
                        'model' => $result['model'],
                        'tokens_used' => $result['tokens_used'],
                    ],
                    'generation_time_ms' => $generationTimeMs,
                    'status' => 'completed',
                ]);

                // Deduct credits
                $this->creditService->deductCredits(
                    $user,
                    $creditsRequired,
                    "Text generation: " . substr($data['prompt'], 0, 50) . "...",
                    [
                        'source_type' => 'text_generation',
                        'content_id' => $content->id,
                    ]
                );

                return [
                    'content' => $content,
                    'credits_used' => $creditsRequired,
                    'generation_time_ms' => $generationTimeMs,
                ];
            } else {
                throw new \Exception("Text-gen service error: {$response->status()}");
            }
        } catch (\Exception $e) {
            $content->update([
                'status' => 'failed',
                'error_message' => $e->getMessage(),
            ]);

            Log::error("Text generation failed: {$e->getMessage()}");

            throw $e;
        }
    }

    /**
     * Generate image
     */
    public function generateImage(User $user, array $data): array
    {
        $creditsRequired = $this->calculateCredits('image', $data);
        $serviceUrl = $this->serviceUrls['image-gen'];

        if (!$this->creditService->hasCredits($user, $creditsRequired)) {
            throw new \Exception('Insufficient credits');
        }

        $content = GeneratedContent::create([
            'tenant_id' => $user->tenant_id,
            'user_id' => $user->id,
            'type' => 'image',
            'service' => 'image-gen',
            'model' => $data['model'] ?? 'stable-diffusion-xl',
            'prompt' => $data['prompt'],
            'status' => 'processing',
            'credits_used' => $creditsRequired,
        ]);

        $startTime = microtime(true);

        try {
            $response = Http::timeout(180)->post("{$serviceUrl}/api/v1/generate/image", [
                'prompt' => $data['prompt'],
                'negative_prompt' => $data['negative_prompt'] ?? null,
                'model' => $data['model'] ?? 'stable-diffusion-xl',
                'width' => $data['width'] ?? 1024,
                'height' => $data['height'] ?? 1024,
                'num_images' => $data['num_images'] ?? 1,
                'style' => $data['style'] ?? null,
            ]);

            $generationTimeMs = (int) ((microtime(true) - $startTime) * 1000);

            if ($response->successful()) {
                $result = $response->json();

                $content->update([
                    'result' => $result['image_urls'][0] ?? null,
                    'result_url' => $result['image_urls'][0] ?? null,
                    'metadata' => $result,
                    'generation_time_ms' => $generationTimeMs,
                    'status' => 'completed',
                ]);

                $this->creditService->deductCredits(
                    $user,
                    $creditsRequired,
                    "Image generation: " . substr($data['prompt'], 0, 50) . "...",
                    [
                        'source_type' => 'image_generation',
                        'content_id' => $content->id,
                    ]
                );

                return [
                    'content' => $content,
                    'image_url' => $content->result_url,
                    'credits_used' => $creditsRequired,
                    'generation_time_ms' => $generationTimeMs,
                ];
            } else {
                throw new \Exception("Image-gen service error: {$response->status()}");
            }
        } catch (\Exception $e) {
            $content->update([
                'status' => 'failed',
                'error_message' => $e->getMessage(),
            ]);

            Log::error("Image generation failed: {$e->getMessage()}");

            throw $e;
        }
    }

    /**
     * Generate video
     */
    public function generateVideo(User $user, array $data): array
    {
        $creditsRequired = $this->calculateCredits('video', $data);
        $serviceUrl = $this->serviceUrls['video-gen'];

        if (!$this->creditService->hasCredits($user, $creditsRequired)) {
            throw new \Exception('Insufficient credits');
        }

        $content = GeneratedContent::create([
            'tenant_id' => $user->tenant_id,
            'user_id' => $user->id,
            'type' => 'video',
            'service' => 'video-gen',
            'model' => $data['model'] ?? 'zeroscope-small',
            'prompt' => $data['prompt'],
            'status' => 'processing',
            'credits_used' => $creditsRequired,
        ]);

        // Queue video generation (long-running)
        // ... dispatch job ...

        return [
            'content' => $content,
            'credits_reserved' => $creditsRequired,
        ];
    }

    /**
     * Generate voice
     */
    public function generateVoice(User $user, array $data): array
    {
        $creditsRequired = $this->calculateCredits('voice', $data);
        $serviceUrl = $this->serviceUrls['voice-gen'];

        if (!$this->creditService->hasCredits($user, $creditsRequired)) {
            throw new \Exception('Insufficient credits');
        }

        $content = GeneratedContent::create([
            'tenant_id' => $user->tenant_id,
            'user_id' => $user->id,
            'type' => 'voice',
            'service' => 'voice-gen',
            'model' => $data['model'] ?? 'xtts',
            'prompt' => $data['text'],
            'status' => 'processing',
            'credits_used' => $creditsRequired,
        ]);

        $startTime = microtime(true);

        try {
            $response = Http::timeout(60)->post("{$serviceUrl}/api/v1/tts/generate", [
                'text' => $data['text'],
                'speaker_wav' => $data['speaker'] ?? null,
                'language' => $data['language'] ?? 'en',
            ]);

            $generationTimeMs = (int) ((microtime(true) - $startTime) * 1000);

            if ($response->successful()) {
                $result = $response->json();

                $content->update([
                    'result' => $result['audio_url'],
                    'result_url' => $result['audio_url'],
                    'metadata' => $result,
                    'generation_time_ms' => $generationTimeMs,
                    'status' => 'completed',
                ]);

                $this->creditService->deductCredits(
                    $user,
                    $creditsRequired,
                    "Voice generation: " . substr($data['text'], 0, 50) . "...",
                    [
                        'source_type' => 'voice_generation',
                        'content_id' => $content->id,
                    ]
                );

                return [
                    'content' => $content,
                    'audio_url' => $content->result_url,
                    'credits_used' => $creditsRequired,
                    'generation_time_ms' => $generationTimeMs,
                ];
            } else {
                throw new \Exception("Voice-gen service error: {$response->status()}");
            }
        } catch (\Exception $e) {
            $content->update([
                'status' => 'failed',
                'error_message' => $e->getMessage(),
            ]);

            Log::error("Voice generation failed: {$e->getMessage()}");

            throw $e;
        }
    }

    /**
     * Calculate credits required for generation
     */
    protected function calculateCredits(string $type, array $data): int
    {
        $baseCredits = match ($type) {
            'text' => config('services.ai.credits.text_base', 1),
            'image' => config('services.ai.credits.image_base', 10),
            'video' => config('services.ai.credits.video_base', 50),
            'voice' => config('services.ai.credits.voice_base', 5),
            default => 1,
        };

        // Adjust based on parameters
        if ($type === 'text' && isset($data['max_tokens'])) {
            $multiplier = $data['max_tokens'] / 500;
            return (int) ceil($baseCredits * $multiplier);
        }

        if ($type === 'image' && isset($data['num_images'])) {
            return $baseCredits * $data['num_images'];
        }

        return $baseCredits;
    }

    /**
     * Get generation status
     */
    public function getGenerationStatus(User $user, int $contentId): array
    {
        $content = GeneratedContent::where('tenant_id', $user->tenant_id)
            ->where('id', $contentId)
            ->firstOrFail();

        return [
            'id' => $content->id,
            'status' => $content->status,
            'type' => $content->type,
            'service' => $content->service,
            'progress' => $this->calculateProgress($content),
            'result_url' => $content->result_url,
            'error_message' => $content->error_message,
            'created_at' => $content->created_at,
        ];
    }

    /**
     * Calculate progress percentage
     */
    protected function calculateProgress(GeneratedContent $content): int
    {
        return match ($content->status) {
            'completed' => 100,
            'failed' => 0,
            'processing' => 50,
            default => 0,
        };
    }
}
```

---

## 🎨 Design System Generator

### Integration du Service Prompt-Gen

Le **Design System Generator** utilise le service **prompt-gen** (déjà existant dans `services/prompt-gen`) pour générer des systèmes de design complets pour les marques.

### Flux de Génération

```
1. User soumet un prompt → Backend Laravel
2. Backend vérifie les crédits (50 crédits requis)
3. Backend crée un enregistrement DesignSystemGeneration
4. Backend appelle prompt-gen service
5. prompt-gen génère le design system:
   - Brand personality
   - Color palette
   - Typography
   - Voice & tone guidelines
   - Visual style guidelines
6. Backend sauvegarde les résultats
7. Backend déduit les crédits
8. Frontend affiche le design system généré
```

### Données Générées

```json
{
  "brand_name": "TechStartup Inc.",
  "industry": "Technology",
  "target_audience": "Young professionals, 25-40",
  "brand_values": [
    "Innovation",
    "Simplicity",
    "Trust",
    "Accessibility"
  ],
  "brand_personality": {
    "traits": ["Modern", "Professional", "Approachable"],
    "tone": "Friendly but professional",
    "style": "Clean and minimalist"
  },
  "color_palette": {
    "primary": "#2563EB",
    "secondary": "#10B981",
    "accent": "#F59E0B",
    "background": "#FFFFFF",
    "text": "#1F2937",
    "gradients": ["#2563EB → #10B981", "#F59E0B → #EF4444"]
  },
  "typography": {
    "headings": {
      "font": "Inter",
      "weights": [700, 600, 500]
    },
    "body": {
      "font": "Inter",
      "weights": [400, 500, 600]
    },
    "sizes": {
      "h1": "48px",
      "h2": "36px",
      "h3": "24px",
      "body": "16px"
    }
  },
  "voice_guidelines": "Use clear, concise language. Be direct but friendly. Avoid jargon.",
  "tone_guidelines": "Professional, approachable, confident but not arrogant.",
  "visual_style": {
    "imagery": "Modern, clean, tech-focused",
    "iconography": "Minimalist line icons",
    "illustrations": "Flat design, colorful",
    "photography": "High-quality, diverse, modern"
  }
}
```

### Utilisation du Design System

Une fois généré, le design system peut être utilisé pour:

1. **Génération de contenu cohérent** : Les services IA utilisent les guidelines de marque
2. **Templates marketing** : Création de emails, posts sociaux, etc. à brand
3. **Personnalisation automatique** : Tout le contenu généré suit le style de marque

### Endpoint Prompt-Gen

```bash
POST http://prompt-gen:8004/api/v1/generate/prompt
Content-Type: application/json

{
  "prompt": "Create a modern tech brand design system",
  "type": "design_system",
  "language": "en",
  "temperature": 0.7
}
```

---

## 👥 Gestion des Utilisateurs

### Authentification

**Technologies**: Laravel Sanctum (API tokens)

```php
// Login
POST /api/v1/auth/login
{
  "email": "user@example.com",
  "password": "password123"
}

// Response
{
  "success": true,
  "data": {
    "user": {...},
    "token": "sanctum_token_here"
  }
}
```

### Rôles et Permissions

**Rôles disponibles**:

- `super_admin` - Accès complet à tous les tenants
- `admin` - Administration du tenant
- `user` - Utilisateur standard
- `viewer` - Lecture seule

**Middleware de permissions**:

```php
// Middleware/RoleMiddleware.php
public function handle($request, Closure $next, string $role)
{
    if (!auth()->user()?->hasRole($role)) {
        abort(403, 'Unauthorized');
    }

    return $next($request);
}

// Usage
Route::middleware(['auth:sanctum', 'role:admin'])
    ->group(function () {
        // Admin routes
    });
```

### Multi-Tenancy

**Isolation des données**:

- Chaque requête est automatiquement scopée par `tenant_id`
- Middleware `TenantMiddleware` injecte le tenant courant
- Tous les models utilisent le trait `HasTenant`

```php
// Core/Traits/HasTenant.php
trait HasTenant
{
    protected static function bootHasTenant()
    {
        static::creating(function ($model) {
            if (auth()->check() && empty($model->tenant_id)) {
                $model->tenant_id = auth()->user()->tenant_id;
            }
        });

        static::addGlobalScope('tenant', function ($query) {
            if (auth()->check()) {
                $query->where('tenant_id', auth()->user()->tenant_id);
            }
        });
    }
}
```

---

## 💳 Gestion des Paiements

### Intégration Stripe

**Fonctionnalités**:

- Abonnements mensuels/annuels
- Paiements one-time (crédits)
- Webhooks pour les événements Stripe
- Gestion des factures

**Plans disponibles**:

```php
// config/services.stripe.plans
'starter' => [
    'name' => 'Starter',
    'price_id' => 'price_xxx',
    'credits_per_month' => 500,
    'amount' => 29.00,
],
'professional' => [
    'name' => 'Professional',
    'price_id' => 'price_yyy',
    'credits_per_month' => 2000,
    'amount' => 99.00,
],
'enterprise' => [
    'name' => 'Enterprise',
    'price_id' => 'price_zzz',
    'credits_per_month' => 10000,
    'amount' => 299.00,
],
```

### Processus de Paiement

```
1. User sélectionne un plan → Backend Laravel
2. Backend crée une session Stripe Checkout
3. User est redirigé vers Stripe
4. User complète le paiement
5. Stripe envoie un webhook → Backend
6. Backend crée l'abonnement
7. Backend ajoute les crédits au tenant
8. User notifié
```

### Webhooks Stripe

```php
POST /api/v1/billing/webhook/stripe
Content-Type: application/json

{
  "type": "invoice.payment_succeeded",
  "data": {
    "object": {
      "subscription": "sub_xxx",
      "total": 9900,
      "currency": "usd"
    }
  }
}
```

### Packages de Crédits

```php
CreditPackages:
- 500 credits  - $19
- 1000 credits - $35
- 2500 credits - $79
- 5000 credits - $149
```

---

## 🔌 Intégration Services IA

### Communication HTTP

Le backend Laravel communique avec les services FastAPI via HTTP:

```php
// Service URLs (config/services.ai)
'text_gen_url' => 'http://text-gen:8001',
'image_gen_url' => 'http://image-gen:8002',
'video_gen_url' => 'http://video-gen:8003',
'voice_gen_url' => 'http://voice-gen:8004',
'prompt_gen_url' => 'http://prompt-gen:8005',
```

### Resilience et Retry

```php
// HTTP Client avec retry
$response = Http::retry(3, 100)
    ->timeout(120)
    ->post($serviceUrl, $payload);
```

### Circuit Breaker

```php
// Si un service échoue 3 fois consécutives
// → Le désactiver temporairement
if ($failureCount >= 3) {
    $this->disableService($serviceName);
    app(NotificationService::class)->notifyServiceDown($serviceName);
}
```

### Monitoring

**Métriques collectées**:

- Temps de réponse des services
- Taux d'échec
- Crédits consommés par service
- Queue depth pour les jobs async

---

## 🏛️ Architecture Décisionnelle

### Patterns de Design Utilisés

1. **Repository Pattern**: Abstraction de l'accès aux données
2. **Service Layer**: Logique métier réutilisable
3. **Factory Pattern**: Création des providers IA
4. **Strategy Pattern**: Permutation entre modèles IA
5. **Observer Pattern**: Événements et notifications

### Choix Techniques

| Décision | Justification |
|----------|---------------|
| **Laravel 10** | Écosystème riche, auth native, queues puissantes |
| **PostgreSQL** | Données relationnelles complexes, JSONB pour flexibilité |
| **Redis** | Cache distribué, queues, sessions |
| **Stripe** | Standard du marché, webhooks fiables |
| **Sanctum** | Auth simple pour API SPA/mobile |
| **Multi-tenancy** | Isolation données, scalabilité |

### Best Practices

1. **Validation**: Form Requests pour toutes les entrées
2. **Error Handling**: Exceptions personnalisées
3. **Logging**: Monolog avec structuration JSON
4. **Testing**: PHPUnit + Pest, 80%+ coverage
5. **API Standards**: JSON:API ou RESTful standard
6. **Documentation**: OpenAPI/Swagger
7. **Security**: Input sanitization, SQL injection prevention, XSS protection

### Scalabilité

**Horizontal Scaling**:

- Stateless services
- Load balancer (Nginx/HAProxy)
- Database read replicas
- Redis cluster
- Queue workers séparés

**Vertical Scaling**:

- Optimisations CPU (quantization)
- Lazy loading des modèles IA
- Cache distribué
- Database indexing

---

## 📚 Conclusion

Cette architecture backend est conçue pour être:

- ✅ **Flexible**: Ajout facile de nouveaux services IA
- ✅ **Strong**: Typage, validation, isolation multi-tenant
- ✅ **Organisée**: Structure modulaire, séparation des responsabilités
- ✅ **Scalable**: Horizontalement et verticalement
- ✅ **Maintenable**: Code documenté, testé, standards respectés

### Prochaines Étapes

1. Implémenter l'architecture dans le repository Laravel
2. Créer les migrations database
3. Développer les controllers et services
4. Intégrer les services IA
5. Tests E2E
6. Documentation API
7. Déploiement

---

**Version**: 1.0.0
**Date**: 5 Mai 2026
**Auteur**: AI Marketing SaaS Team
**Statut**: Architecture validée, prête pour implémentation
