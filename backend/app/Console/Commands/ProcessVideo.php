<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;

class ProcessVideo extends Command
{
    protected $signature = 'video:process {id} {prompt} {duration}';
    protected $description = 'Process video generation in background with long timeout';

    private $videoGenUrl = 'http://127.0.0.1:8003/api/v1';

    public function handle()
    {
        $generationId = $this->argument('id');
        $prompt = $this->argument('prompt');
        $duration = (int)$this->argument('duration');

        $this->info("Starting video generation for ID: {$generationId}");
        Log::info("Processing video generation", ['id' => $generationId]);

        try {
            // Timeout de 20 minutes (1200 secondes)
            $response = Http::timeout(1200)->post($this->videoGenUrl . '/generate/video', [
                'prompt' => $prompt,
                'duration' => $duration,
                'aspect_ratio' => '9:16'
            ]);

            $this->info("Response status: " . $response->status());

            if ($response->successful()) {
                $result = $response->json();
                $this->info("Video generation completed successfully");
                Log::info("Video generation completed", ['id' => $generationId]);

                // La vidéo sera détectée par le polling
                // Pas besoin de mettre à jour le statut ici, le fichier sera trouvé

            } else {
                $this->error("Video generation failed: " . $response->body());
                Log::error("Video generation failed", [
                    'id' => $generationId,
                    'status' => $response->status(),
                    'body' => $response->body()
                ]);

                DB::table('generations')
                    ->where('id', $generationId)
                    ->update([
                        'status' => 'failed',
                        'metadata' => json_encode(['error' => $response->body()]),
                        'updated_at' => now()
                    ]);
            }
        } catch (\Exception $e) {
            $this->error("Exception: " . $e->getMessage());
            Log::error("Video generation exception", [
                'id' => $generationId,
                'error' => $e->getMessage()
            ]);

            DB::table('generations')
                ->where('id', $generationId)
                ->update([
                    'status' => 'failed',
                    'metadata' => json_encode(['error' => $e->getMessage()]),
                    'updated_at' => now()
                ]);
        }
    }
}
