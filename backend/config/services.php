<?php

return [
    /*
    |--------------------------------------------------------------------------
    | Third Party Services
    |--------------------------------------------------------------------------
    |
    | This file is for storing the credentials for third party services such
    | as Mailgun, Postmark, AWS and more. This file provides the de facto
    | location for this type of information, allowing packages to have
    | a conventional file to locate the various service credentials.
    |
    */

    'postmark' => [
        'token' => env('POSTMARK_TOKEN'),
    ],

    'ses' => [
        'key' => env('AWS_ACCESS_KEY_ID'),
        'secret' => env('AWS_SECRET_ACCESS_KEY'),
        'region' => env('AWS_DEFAULT_REGION', 'us-east-1'),
    ],

    'slack' => [
        'notifications' => [
            'bot_user_oauth_token' => env('SLACK_BOT_USER_OAUTH_TOKEN'),
            'channel' => env('SLACK_BOT_USER_DEFAULT_CHANNEL'),
        ],
    ],

    'stripe' => [
        'key' => env('STRIPE_KEY'),
        'secret' => env('STRIPE_SECRET'),
        'webhook_secret' => env('STRIPE_WEBHOOK_SECRET'),
        'plans' => [
            'price_starter' => ['type' => 'starter', 'credits' => 500],
            'price_professional' => ['type' => 'professional', 'credits' => 2000],
            'price_enterprise' => ['type' => 'enterprise', 'credits' => 10000],
        ],
    ],

    'ai' => [
        'text_gen_url' => env('AI_TEXT_GEN_URL', 'http://localhost:8001'),
        'image_gen_url' => env('AI_IMAGE_GEN_URL', 'http://localhost:8002'),
        'video_gen_url' => env('AI_VIDEO_GEN_URL', 'http://localhost:8003'),
        'voice_gen_url' => env('AI_VOICE_GEN_URL', 'http://localhost:8004'),
        'prompt_gen_url' => env('AI_PROMPT_GEN_URL', 'http://localhost:8005'),
        'credits' => [
            'text' => (int) env('AI_TEXT_CREDITS', 1),
            'image' => (int) env('AI_IMAGE_CREDITS', 10),
            'video' => (int) env('AI_VIDEO_CREDITS', 50),
            'voice' => (int) env('AI_VOICE_CREDITS', 5),
            'design_system' => (int) env('AI_DESIGN_SYSTEM_CREDITS', 50),
        ],
    ],

];