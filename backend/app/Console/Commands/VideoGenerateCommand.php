<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

class VideoGenerateCommand extends Command
{
    protected $signature = 'video:generate {id} {prompt} {duration}';
    protected $description = 'Generate video in background';

    private $videoGenUrl = 'http://127.0.0.1:8003/api/v1';

    public function handle()
    {
        $generationId = $this->argument('id');
        $prompt = $this->argument('prompt');
        $duration = (int)$this->argument('duration');

        $this->info("Processing video generation ID: {$generationId}");

        try {
            $response = Http::timeout(1200)->post($this->videoGenUrl . '/generate/video', [
                'prompt' => $prompt,
                'duration' => $duration,
                'aspect_ratio' => '9:16'
            ]);

            if ($response->successful()) {
                $this->info("Video generation completed for ID: {$generationId}");
                Log::info("Video generation completed", ['id' => $generationId]);
            } else {
                $this->error("Video generation failed: " . $response->body());
                Log::error("Video generation failed", [
                    'id' => $generationId,
                    'error' => $response->body()
                ]);
            }
        } catch (\Exception $e) {
            $this->error("Exception: " . $e->getMessage());
            Log::error("Video generation exception", [
                'id' => $generationId,
                'error' => $e->getMessage()
            ]);
        }
    }
}
