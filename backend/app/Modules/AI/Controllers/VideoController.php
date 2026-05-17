<?php

namespace App\Modules\AI\Controllers;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Str;

class VideoController extends Controller
{
    private $videoGenUrl = 'http://127.0.0.1:8003/api/v1';
    private $videoOutputDir = 'C:/Users/r/Desktop/ai-marketing-saas/services/video-gen/output/videos';

    public function getModels(Request $request)
    {
        return response()->json([
            'models' => [
                ['id' => 'marketing', 'name' => 'Marketing Video', 'type' => 'image+voice+animation', 'max_duration' => 60],
                ['id' => 'zeroscope-small', 'name' => 'Zeroscope Small', 'type' => 'text-to-video', 'max_duration' => 4],
                ['id' => 'modelscope', 'name' => 'ModelScope', 'type' => 'text-to-video', 'max_duration' => 4]
            ]
        ]);
    }

    public function generate(Request $request)
    {
        $user = $request->user();

        $request->validate([
            'prompt' => 'required|string|min:10|max:2000',
            'model' => 'string',
            'duration' => 'integer|min:1|max:60'
        ]);

        $cost = 25;

        if ($user->credits_balance < $cost) {
            return response()->json(['error' => 'Crédits insuffisants'], 402);
        }

        try {
            Log::info('Calling video-gen API', [
                'prompt' => $request->prompt,
                'duration' => $request->duration ?? 15
            ]);

            // Appel au service video-gen
            $response = Http::timeout(1200)->post($this->videoGenUrl . '/generate/video', [
                'prompt' => $request->prompt,
                'duration' => (int)($request->duration ?? 15),
                'aspect_ratio' => '9:16'
            ]);

            Log::info('Video-gen response status: ' . $response->status());

            if (!$response->successful()) {
                Log::error('Video-gen error: ' . $response->body());
                return response()->json(['error' => 'Erreur video-gen: ' . $response->body()], 500);
            }

            // Attendre un peu que le fichier soit écrit
            sleep(2);

            // Chercher la vidéo générée dans le dossier output
            $videoUrl = $this->getLatestVideoFromOutput();

            if (!$videoUrl) {
                Log::error('No video found in output directory');
                return response()->json(['error' => 'Vidéo non trouvée'], 500);
            }

            // Déduire les crédits
            $user->credits_balance -= $cost;
            $user->credits_used += $cost;
            $user->save();

            // Enregistrer dans l'historique
            DB::table('generations')->insert([
                'user_id' => $user->id,
                'type' => 'video',
                'prompt' => substr($request->prompt, 0, 200),
                'content' => $videoUrl,
                'model' => $request->model ?? 'marketing',
                'credits_used' => $cost,
                'status' => 'completed',
                'metadata' => json_encode(['duration' => $request->duration ?? 15]),
                'created_at' => now(),
                'updated_at' => now()
            ]);

            return response()->json([
                'success' => true,
                'video_url' => $videoUrl,
                'credits_used' => $cost,
                'credits_remaining' => $user->credits_balance,
                'duration' => $request->duration ?? 15
            ]);

        } catch (\Exception $e) {
            Log::error('Generate exception: ' . $e->getMessage());
            return response()->json(['error' => $e->getMessage()], 500);
        }
    }

    private function getLatestVideoFromOutput()
    {
        if (!is_dir($this->videoOutputDir)) {
            Log::error('Output directory not found: ' . $this->videoOutputDir);
            return null;
        }

        $files = scandir($this->videoOutputDir);

        // Chercher les fichiers vidéo
        $videoFiles = array_filter($files, function($file) {
            return preg_match('/\.(mp4|webm|mov)$/i', $file);
        });

        if (empty($videoFiles)) {
            Log::error('No video files found in directory');
            return null;
        }

        // Trier par date de modification (le plus récent en premier)
        usort($videoFiles, function($a, $b) {
            $pathA = $this->videoOutputDir . '/' . $a;
            $pathB = $this->videoOutputDir . '/' . $b;
            return filemtime($pathB) - filemtime($pathA);
        });

        $latestVideo = $videoFiles[0];
        $sourcePath = $this->videoOutputDir . '/' . $latestVideo;

        Log::info('Found latest video: ' . $latestVideo);
        Log::info('Source path: ' . $sourcePath);
        Log::info('File size: ' . filesize($sourcePath) . ' bytes');

        // Copier vers le storage Laravel
        $filename = 'video_' . time() . '_' . Str::random(8) . '.mp4';
        $storagePath = storage_path('app/public/videos/' . $filename);

        if (!file_exists(dirname($storagePath))) {
            mkdir(dirname($storagePath), 0755, true);
        }

        if (copy($sourcePath, $storagePath)) {
            $url = Storage::url('videos/' . $filename);
            Log::info('Video copied to: ' . $url);
            return $url;
        } else {
            Log::error('Failed to copy video file');
            return null;
        }
    }

    public function getHistory(Request $request)
    {
        $user = $request->user();

        $history = DB::table('generations')
            ->where('user_id', $user->id)
            ->where('type', 'video')
            ->orderBy('created_at', 'desc')
            ->get();

        return response()->json(['data' => $history]);
    }

    public function deleteVideo($id, Request $request)
    {
        $user = $request->user();

        $deleted = DB::table('generations')
            ->where('id', $id)
            ->where('user_id', $user->id)
            ->where('type', 'video')
            ->delete();

        return response()->json(['success' => $deleted]);
    }
}
