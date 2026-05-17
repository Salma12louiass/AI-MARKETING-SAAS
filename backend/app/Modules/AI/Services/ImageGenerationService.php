<?php
// app/Modules/AI/Services/ImageGenerationService.php

namespace App\Modules\AI\Services;

use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Str;

class ImageGenerationService
{
    protected $apiUrl;
    protected $timeout;
    protected $storagePath;

    public function __construct()
    {
        $this->apiUrl = config('services.fastapi.url', 'http://localhost:8001');
        $this->timeout = config('services.fastapi.timeout', 120);
        $this->storagePath = 'generated_images';

        // Créer le dossier de stockage s'il n'existe pas
        if (!Storage::disk('public')->exists($this->storagePath)) {
            Storage::disk('public')->makeDirectory($this->storagePath);
        }
    }

    public function generate(array $params): array
    {
        try {
            Log::info('Calling FastAPI for image generation', ['params' => $params]);

            // Appeler le service FastAPI
            $response = Http::timeout($this->timeout)
                ->post($this->apiUrl . '/api/v1/generate/image', [
                    'prompt' => $params['prompt'],
                    'model' => $params['model'] ?? 'stable-diffusion-1.5',
                    'size' => $params['size'] ?? '512x512',
                    'num_inference_steps' => $params['num_inference_steps'] ?? 15,
                    'guidance_scale' => $params['guidance_scale'] ?? 7.5,
                    'negative_prompt' => $params['negative_prompt'] ?? null,
                    'seed' => $params['seed'] ?? null,
                    'language' => $params['language'] ?? 'auto'
                ]);

            Log::info('FastAPI response status', ['status' => $response->status()]);

            if ($response->successful()) {
                $data = $response->json();

                // Vérifier que l'image a bien été générée
                if (isset($data['success']) && $data['success'] === true && isset($data['image_base64'])) {
                    // Sauvegarder l'image
                    $imagePath = $this->saveImage($data['image_base64'], $data['image_id'] ?? Str::random(8));

                    return [
                        'success' => true,
                        'images' => [[
                            'id' => $data['image_id'] ?? Str::random(8),
                            'url' => $imagePath,
                            'base64' => $data['image_base64'],
                            'width' => $data['width'] ?? 512,
                            'height' => $data['height'] ?? 512,
                            'model' => $data['model'] ?? 'stable-diffusion-1.5',
                            'generation_time_ms' => $data['generation_time_ms'] ?? 0
                        ]]
                    ];
                }
            }

            Log::error('FastAPI error: ' . $response->body());
            return [
                'success' => false,
                'message' => $response->json()['detail']['message'] ?? 'Erreur de génération d\'image'
            ];

        } catch (\Illuminate\Http\Client\ConnectionException $e) {
            Log::error('FastAPI connection error: ' . $e->getMessage());
            return [
                'success' => false,
                'message' => 'Service de génération d\'images indisponible. Vérifiez que le service FastAPI est démarré sur le port 8001.'
            ];
        } catch (\Exception $e) {
            Log::error('Image generation service error: ' . $e->getMessage());
            return [
                'success' => false,
                'message' => 'Erreur technique: ' . $e->getMessage()
            ];
        }
    }

    private function saveImage(string $base64, string $imageId): string
    {
        try {
            $imageData = base64_decode($base64);
            $filename = "{$this->storagePath}/{$imageId}.png";

            // Sauvegarder dans storage/public
            Storage::disk('public')->put($filename, $imageData);

            // Retourner l'URL publique
            return Storage::url($filename);

        } catch (\Exception $e) {
            Log::error('Failed to save image: ' . $e->getMessage());
            return '';
        }
    }

    public function getHealth(): array
    {
        try {
            $response = Http::timeout(5)->get($this->apiUrl . '/health');
            return $response->json();
        } catch (\Exception $e) {
            return ['status' => 'unhealthy', 'error' => $e->getMessage()];
        }
    }
}
