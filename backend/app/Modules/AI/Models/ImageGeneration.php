<?php
// app/Modules/AI/Models/ImageGeneration.php

namespace App\Modules\AI\Models;

use Illuminate\Database\Eloquent\Model;
use App\Models\User;

class ImageGeneration extends Model
{
    protected $table = 'image_generations';

    protected $fillable = [
        'user_id',
        'prompt',
        'style',
        'quality',
        'size',
        'image_url',
        'image_base64',
        'width',
        'height',
        'model',
        'credits_cost',
        'status',
        'progress',
        'generation_time_ms',
        'metadata'
    ];

    protected $casts = [
        'metadata' => 'array',
        'width' => 'integer',
        'height' => 'integer',
        'credits_cost' => 'integer',
        'progress' => 'integer',
        'generation_time_ms' => 'integer'
    ];

    public function user()
    {
        return $this->belongsTo(User::class);
    }
}
