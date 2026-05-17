<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Str;

class CheckVideo extends Command
{
    protected $signature = 'video:check {generation_id}';
    protected $description = 'Check if video is generated';

    public function handle()
    {
        $generationId = $this->argument('generation_id');
        $videoDir = 'C:/Users/r/Desktop/ai-marketing-saas/services/video-gen/output/videos';

        // Attendre que la vidéo soit générée
        $maxWait = 600; // 10 minutes
        $waited = 0;

        while ($waited < $maxWait) {
            if (is_dir($videoDir)) {
                $files = scandir($videoDir);
                $videoFiles = array_filter($files, function($file) {
                    return preg_match('/\.(mp4|webm|mov)$/i', $file);
                });

                if (!empty($videoFiles)) {
                    usort($videoFiles, function($a, $b) use ($videoDir) {
                        return filemtime($videoDir . '/' . $b) - filemtime($videoDir . '/' . $a);
                    });

                    $latestVideo = $videoFiles[0];
                    $filename = 'video_' . time() . '_' . Str::random(8) . '.mp4';
                    $storagePath = storage_path('app/public/videos/' . $filename);

                    if (!file_exists(dirname($storagePath))) {
                        mkdir(dirname($storagePath), 0755, true);
                    }

                    copy($videoDir . '/' . $latestVideo, $storagePath);
                    $videoUrl = Storage::url('videos/' . $filename);

                    DB::table('generations')
                        ->where('id', $generationId)
                        ->update([
                            'status' => 'completed',
                            'content' => $videoUrl,
                            'updated_at' => now()
                        ]);

                    $this->info('Video found and saved');
                    return;
                }
            }

            sleep(5);
            $waited += 5;
            $this->info("Waiting for video... ({$waited}s)");
        }

        $this->error('Video generation timeout');
    }
}
