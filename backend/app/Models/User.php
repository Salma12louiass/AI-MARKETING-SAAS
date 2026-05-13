<?php

namespace App\Models;

use Laravel\Sanctum\HasApiTokens;
use Illuminate\Notifications\Notifiable;
use Illuminate\Database\Eloquent\SoftDeletes;
use Illuminate\Foundation\Auth\User as Authenticatable;
use App\Core\Traits\HasTenant;
use App\Core\Traits\HasCredits;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class User extends Authenticatable
{
    use HasApiTokens, Notifiable, SoftDeletes, HasTenant, HasCredits;

    protected $fillable = [
        'tenant_id', 'email', 'password', 'first_name', 'last_name',
        'phone', 'avatar_url', 'role', 'status', 'email_verified_at',
        'last_login_at', 'credits_balance', 'credits_used'
    ];

    protected $hidden = ['password', 'remember_token'];

    protected $casts = [
        'email_verified_at' => 'datetime',
        'last_login_at' => 'datetime',
        'credits_balance' => 'integer',
        'credits_used' => 'integer',
    ];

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
}