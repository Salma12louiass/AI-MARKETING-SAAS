<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;

class GenerateVideo extends Command
{
    protected $signature = 'video:generate {id} {prompt} {duration}';
    protected $description = 'Generate video in background';

    private $videoGenUrl = 'http://127.0.0.1:8003/api/v1';

    public function handle()
    {
        $generationId = $this->argument('id');
        $prompt = $this->argument('prompt');
        $duration = $this->argument('duration');

        Log::info('Background video generation started', ['id' => $generationId]);

        try {
            $response = Http::timeout(900)->post($this->videoGenUrl . '/generate/video', [
                'prompt' => $prompt,
                'duration' => $duration,
                'aspect_ratio' => '9:16'
            ]);

            if ($response->successful()) {
                DB::table('generations')
                    ->where('id', $generationId)
                    ->update([
                        'status' => 'completed',
                        'updated_at' => now()
                    ]);
                Log::info('Video generation completed', ['id' => $generationId]);
            } else {
                DB::table('generations')
                    ->where('id', $generationId)
                    ->update([
                        'status' => 'failed',
                        'metadata' => json_encode(['error' => $response->body()]),
                        'updated_at' => now()
                    ]);
                Log::error('Video generation failed', ['id' => $generationId, 'error' => $response->body()]);
            }
        } catch (\Exception $e) {
            DB::table('generations')
                ->where('id', $generationId)
                ->update([
                    'status' => 'failed',
                    'metadata' => json_encode(['error' => $e->getMessage()]),
                    'updated_at' => now()
                ]);
            Log::error('Video generation exception', ['id' => $generationId, 'error' => $e->getMessage()]);
        }
    }
}
