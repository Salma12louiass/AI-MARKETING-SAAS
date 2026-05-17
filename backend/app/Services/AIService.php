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
            'text' => config('services.ai.text_gen_url', 'http://localhost:8004'),
            'image' => config('services.ai.image_gen_url', 'http://localhost:8001'),
            'video' => config('services.ai.video_gen_url', 'http://localhost:8003'),
            'voice' => config('services.ai.voice_gen_url', 'http://localhost:8002'),
            'prompt' => config('services.ai.prompt_gen_url', 'http://localhost:8005'),
        ];
    }

    protected function getCredits(string $type, array $data = []): int
    {
        $baseCredits = match ($type) {
            'text' => config('services.ai.credits.text', 1),
            'image' => config('services.ai.credits.image', 10),
            'video' => config('services.ai.credits.video', 50),
            'voice' => config('services.ai.credits.voice', 5),
            'design_system' => config('services.ai.credits.design_system', 50),
            default => 1,
        };

        if ($type === 'text' && isset($data['max_tokens'])) {
            return (int) ceil($baseCredits * ($data['max_tokens'] / 500));
        }

        if ($type === 'image' && isset($data['num_images'])) {
            return $baseCredits * $data['num_images'];
        }

        return $baseCredits;
    }

    public function generateText(User $user, array $data): array
    {
        $creditsRequired = $this->getCredits('text', $data);
        $serviceUrl = $this->serviceUrls['text'];

        if (!$this->creditService->hasCredits($user, $creditsRequired)) {
            throw new \Exception('Insufficient credits');
        }

        $content = GeneratedContent::create([
            'tenant_id' => $user->tenant_id,
            'user_id' => $user->id,
            'type' => 'text',
            'service' => 'text-gen',
            'model' => $data['model'] ?? 'phi-3-3.8b',
            'prompt' => $data['prompt'],
            'status' => 'processing',
            'credits_used' => $creditsRequired,
        ]);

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
                    'result' => $result['generated_text'] ?? $result['text'] ?? '',
                    'metadata' => ['model' => $result['model_used'] ?? $data['model']],
                    'generation_time_ms' => $generationTimeMs,
                    'status' => 'completed',
                ]);

                $this->creditService->deductCredits($user, $creditsRequired, "Text generation", [
                    'source_type' => 'text_generation',
                    'source_id' => $content->id,
                ]);

                return ['content' => $content, 'credits_used' => $creditsRequired, 'generation_time_ms' => $generationTimeMs];
            }

            throw new \Exception("Text-gen error: {$response->status()}");
        } catch (\Exception $e) {
            $content->update(['status' => 'failed', 'error_message' => $e->getMessage()]);
            Log::error("Text generation failed: {$e->getMessage()}");
            throw $e;
        }
    }

    public function generateImage(User $user, array $data): array
    {
        $creditsRequired = $this->getCredits('image', $data);
        $serviceUrl = $this->serviceUrls['image'];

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
            ]);

            $generationTimeMs = (int) ((microtime(true) - $startTime) * 1000);

            if ($response->successful()) {
                $result = $response->json();
                $imageUrl = $result['image_urls'][0] ?? $result['image_url'] ?? null;

                $content->update([
                    'result' => $imageUrl,
                    'result_url' => $imageUrl,
                    'metadata' => $result,
                    'generation_time_ms' => $generationTimeMs,
                    'status' => 'completed',
                ]);

                $this->creditService->deductCredits($user, $creditsRequired, "Image generation", [
                    'source_type' => 'image_generation',
                    'source_id' => $content->id,
                ]);

                return ['content' => $content, 'image_url' => $imageUrl, 'credits_used' => $creditsRequired, 'generation_time_ms' => $generationTimeMs];
            }

            throw new \Exception("Image-gen error: {$response->status()}");
        } catch (\Exception $e) {
            $content->update(['status' => 'failed', 'error_message' => $e->getMessage()]);
            Log::error("Image generation failed: {$e->getMessage()}");
            throw $e;
        }
    }

    public function generateVoice(User $user, array $data): array
    {
        $creditsRequired = $this->getCredits('voice', $data);
        $serviceUrl = $this->serviceUrls['voice'];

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
                $audioUrl = $result['audio_url'] ?? null;

                $content->update([
                    'result' => $audioUrl,
                    'result_url' => $audioUrl,
                    'metadata' => $result,
                    'generation_time_ms' => $generationTimeMs,
                    'status' => 'completed',
                ]);

                $this->creditService->deductCredits($user, $creditsRequired, "Voice generation", [
                    'source_type' => 'voice_generation',
                    'source_id' => $content->id,
                ]);

                return ['content' => $content, 'audio_url' => $audioUrl, 'credits_used' => $creditsRequired];
            }

            throw new \Exception("Voice-gen error: {$response->status()}");
        } catch (\Exception $e) {
            $content->update(['status' => 'failed', 'error_message' => $e->getMessage()]);
            Log::error("Voice generation failed: {$e->getMessage()}");
            throw $e;
        }
    }

    public function getGenerationStatus(User $user, int $contentId): array
    {
        $content = GeneratedContent::where('tenant_id', $user->tenant_id)->where('id', $contentId)->firstOrFail();

        return [
            'id' => $content->id,
            'status' => $content->status,
            'type' => $content->type,
            'result_url' => $content->result_url,
            'error_message' => $content->error_message,
            'created_at' => $content->created_at,
        ];
    }
}
