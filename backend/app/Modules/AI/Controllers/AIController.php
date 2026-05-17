<?php
// app/Modules/AI/Controllers/AIController.php

namespace App\Modules\AI\Controllers;

use App\Http\Controllers\Controller;
use App\Modules\AI\Services\ImageGenerationService;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Log;
use App\Modules\AI\Models\ImageGeneration;

class AIController extends Controller
{
    protected $imageService;

    public function __construct(ImageGenerationService $imageService)
    {
        $this->imageService = $imageService;
    }

    public function generateImage(Request $request)
    {
        try {
            Log::info('Generate image request received', $request->all());

            $request->validate([
                'prompt' => 'required|string|max:1000',
                'style' => 'nullable|string',
                'quality' => 'nullable|string',
                'size' => 'nullable|string',
                'count' => 'nullable|integer|min=1|max=4'
            ]);

            $user = Auth::user();

            if (!$user) {
                return response()->json([
                    'success' => false,
                    'message' => 'Utilisateur non authentifié'
                ], 401);
            }

            // Calcul du coût
            $costPerImage = $this->getCreditCost($request->quality);
            $totalCost = $costPerImage * ($request->count ?? 1);

            // Vérifier les crédits
            if ($user->credits_balance < $totalCost) {
                return response()->json([
                    'success' => false,
                    'message' => 'Crédits insuffisants',
                    'required_credits' => $totalCost,
                    'available_credits' => $user->credits_balance
                ], 402);
            }

            // Appeler FastAPI
            $result = $this->imageService->generate([
                'prompt' => $this->enhancePrompt($request->prompt, $request->style),
                'size' => $request->size ?? '512x512',
                'num_inference_steps' => $this->getStepsByQuality($request->quality)
            ]);

            if (!$result['success']) {
                return response()->json([
                    'success' => false,
                    'message' => $result['message'] ?? 'Erreur de génération'
                ], 500);
            }

            // Sauvegarder en base
            $savedImages = [];
            foreach ($result['images'] as $imageData) {
                $generation = ImageGeneration::create([
                    'user_id' => $user->id,
                    'prompt' => $request->prompt,
                    'style' => $request->style ?? 'realistic',
                    'quality' => $request->quality ?? 'standard',
                    'size' => $request->size ?? '512x512',
                    'image_url' => $imageData['url'],
                    'width' => $imageData['width'],
                    'height' => $imageData['height'],
                    'model' => $imageData['model'],
                    'credits_cost' => $costPerImage,
                    'status' => 'completed',
                    'generation_time_ms' => $imageData['generation_time_ms']
                ]);

                $savedImages[] = [
                    'id' => $generation->id,
                    'url' => $imageData['url'],
                    'width' => $imageData['width'],
                    'height' => $imageData['height']
                ];
            }

            // Débiter les crédits
            $user->credits_balance -= $totalCost;
            $user->save();

            return response()->json([
                'success' => true,
                'images' => $savedImages,
                'total_cost' => $totalCost,
                'remaining_credits' => $user->credits_balance
            ]);

        } catch (\Exception $e) {
            Log::error('Generate image error', [
                'message' => $e->getMessage(),
                'trace' => $e->getTraceAsString()
            ]);

            return response()->json([
                'success' => false,
                'message' => 'Erreur: ' . $e->getMessage()
            ], 500);
        }
    }

    public function getImageHistory(Request $request)
    {
        try {
            $history = ImageGeneration::where('user_id', Auth::id())
                ->orderBy('created_at', 'desc')
                ->paginate(15);

            return response()->json([
                'data' => $history->items(),
                'meta' => [
                    'current_page' => $history->currentPage(),
                    'last_page' => $history->lastPage(),
                    'total' => $history->total()
                ]
            ]);
        } catch (\Exception $e) {
            return response()->json(['data' => [], 'meta' => ['current_page' => 1, 'last_page' => 1, 'total' => 0]]);
        }
    }

    public function deleteImage($id)
    {
        try {
            $image = ImageGeneration::where('user_id', Auth::id())
                ->where('id', $id)
                ->firstOrFail();

            $image->delete();

            return response()->json(['success' => true]);
        } catch (\Exception $e) {
            return response()->json(['success' => false, 'message' => $e->getMessage()], 500);
        }
    }

    private function getCreditCost($quality)
    {
        return match($quality) {
            'standard' => 5,
            'hd' => 10,
            'ultra' => 20,
            default => 5
        };
    }

    private function getStepsByQuality($quality)
    {
        return match($quality) {
            'standard' => 15,
            'hd' => 25,
            'ultra' => 35,
            default => 15
        };
    }

    private function enhancePrompt($prompt, $style)
    {
        $prefixes = [
            'realistic' => 'realistic photo, high quality, detailed',
            'artistic' => 'artistic style, vibrant colors, masterpiece',
            'anime' => 'anime style, manga art, detailed',
            'cinematic' => 'cinematic lighting, dramatic, epic',
            '3d' => '3d render, octane render, highly detailed'
        ];

        $prefix = $prefixes[$style] ?? $prefixes['realistic'];
        return "{$prefix}, {$prompt}";
    }
}
