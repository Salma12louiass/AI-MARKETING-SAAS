<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class DesignSystem extends Model
{
    protected $fillable = [
        'tenant_id', 'user_id', 'name', 'description', 'brand_name',
        'industry', 'target_audience', 'brand_values', 'brand_personality',
        'color_palette', 'typography', 'voice_guidelines', 'tone_guidelines',
        'visual_style', 'logo_url', 'generated_from_prompt', 'metadata', 'is_active'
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

    public function tenant()
    {
        return $this->belongsTo(Tenant::class);
    }

    public function user()
    {
        return $this->belongsTo(User::class);
    }

    public function activate(): void
    {
        $this->update(['is_active' => true]);
    }

    public function deactivate(): void
    {
        $this->update(['is_active' => false]);
    }
}