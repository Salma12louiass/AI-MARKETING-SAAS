<?php

namespace App\Models;

use Illuminate\Database\Eloquent\SoftDeletes;
use Illuminate\Database\Eloquent\Model;

class Campaign extends Model
{
    use SoftDeletes;

    protected $fillable = [
        'tenant_id', 'user_id', 'name', 'description', 'type', 'status',
        'goal', 'target_audience', 'budget', 'start_date', 'end_date', 'settings'
    ];

    protected $casts = [
        'start_date' => 'date',
        'end_date' => 'date',
        'budget' => 'decimal:2',
        'settings' => 'array',
    ];

    public function tenant()
    {
        return $this->belongsTo(Tenant::class);
    }

    public function user()
    {
        return $this->belongsTo(User::class);
    }

    public function generatedContent()
    {
        return $this->hasMany(GeneratedContent::class);
    }

    public function isActive(): bool
    {
        return $this->status === 'active';
    }
}