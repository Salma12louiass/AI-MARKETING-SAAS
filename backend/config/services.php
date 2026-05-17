<?php

return [

    /*
    |--------------------------------------------------------------------------
    | Third Party Services
    |--------------------------------------------------------------------------
    |
    | This file stores credentials and configuration for third-party services
    | such as Stripe, AWS, Slack, AI services, FastAPI microservices, etc.
    |
    */

    // =========================
    // Postmark
    // =========================
    'postmark' => [
        'token' => env('POSTMARK_TOKEN'),
    ],

    // =========================
    // AWS SES
    // =========================
    'ses' => [
        'key' => env('AWS_ACCESS_KEY_ID'),
        'secret' => env('AWS_SECRET_ACCESS_KEY'),
        'region' => env('AWS_DEFAULT_REGION', 'us-east-1'),
    ],

    // =========================
    // Slack Notifications
    // =========================
    'slack' => [
        'notifications' => [
            'bot_user_oauth_token' => env('SLACK_BOT_USER_OAUTH_TOKEN'),
            'channel' => env('SLACK_BOT_USER_DEFAULT_CHANNEL'),
        ],
    ],

    // =========================
    // Stripe Payment Gateway
    // =========================
    'stripe' => [
        'key' => env('STRIPE_KEY'),
        'secret' => env('STRIPE_SECRET'),
        'webhook_secret' => env('STRIPE_WEBHOOK_SECRET'),

        'plans' => [
            'price_starter' => [
                'type' => 'starter',
                'credits' => 500,
            ],

            'price_professional' => [
                'type' => 'professional',
                'credits' => 2000,
            ],

            'price_enterprise' => [
                'type' => 'enterprise',
                'credits' => 10000,
            ],
        ],
    ],

    // =========================
    // AI Microservices
    // =========================
    'ai' => [

        // URLs des services IA
        'text_gen_url' => env('AI_TEXT_GEN_URL', 'http://localhost:8004'),

        'image_gen_url' => env('AI_IMAGE_GEN_URL', 'http://localhost:8001'),

        'video_gen_url' => env('AI_VIDEO_GEN_URL', 'http://localhost:8003'),

        'voice_gen_url' => env('AI_VOICE_GEN_URL', 'http://localhost:8002'),

        'prompt_gen_url' => env('AI_PROMPT_GEN_URL', 'http://localhost:8005'),

        // Configuration crédits
        'credits' => [

            'text' => (int) env('AI_TEXT_CREDITS', 1),

            'image' => (int) env('AI_IMAGE_CREDITS', 10),

            'video' => (int) env('AI_VIDEO_CREDITS', 50),

            'voice' => (int) env('AI_VOICE_CREDITS', 5),

            'design_system' => (int) env('AI_DESIGN_SYSTEM_CREDITS', 50),
        ],
    ],

    // =========================
    // FastAPI Configuration
    // =========================
    'fastapi' => [

        // URL principale du backend FastAPI
        'url' => env('FASTAPI_URL', 'http://localhost:8001'),

        // Timeout des requêtes HTTP
        'timeout' => (int) env('FASTAPI_TIMEOUT', 120),

        // Nombre de tentatives en cas d'échec
        'retry_times' => (int) env('FASTAPI_RETRY_TIMES', 3),

        // Délai entre les tentatives
        'retry_delay' => (int) env('FASTAPI_RETRY_DELAY', 1),
    ],

];
