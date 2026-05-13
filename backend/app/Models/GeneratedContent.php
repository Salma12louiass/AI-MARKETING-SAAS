<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class GeneratedContent extends Model
{
    protected $fillable = [
        'tenant_id', 'user_id', 'campaign_id', 'type', 'service', 'model',
        'prompt', 'result', 'result_url', 'metadata', 'credits_used',
        'generation_time_ms', 'status', 'error_message'
    ];

    protected $casts = [
        'metadata' => 'array',
        'credits_used' => 'integer',
        'generation_time_ms' => 'integer',
    ];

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

    public function isCompleted(): bool
    {
        return $this->status === 'completed';
    }

    public function isFailed(): bool
    {
        return $this->status === 'failed';
    }
}