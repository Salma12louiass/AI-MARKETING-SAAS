<?php

namespace App\Modules\AI\Controllers;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;

class AIController extends Controller
{
    // Génération de texte
    public function generateText(Request $request)
    {
        $user = $request->user();

        $validated = $request->validate([
            'topic' => 'required|string',
            'type' => 'string',
            'tone' => 'string',
            'length' => 'string',
            'language' => 'string'
        ]);

        $costs = ['short' => 5, 'medium' => 10, 'long' => 20];
        $cost = $costs[$validated['length']] ?? 10;

        // Vérifier les crédits
        if ($user->credits_balance < $cost) {
            return response()->json(['error' => 'Crédits insuffisants'], 402);
        }

        // Simulation de génération (à remplacer par appel réel à votre service IA)
        $generatedText = "Voici un texte généré sur le sujet: " . $validated['topic'];

        // Déduire les crédits
        $user->credits_balance -= $cost;
        $user->credits_used += $cost;
        $user->save();

        // Enregistrer la génération
        $generationId = DB::table('generations')->insertGetId([
            'user_id' => $user->id,
            'type' => 'text',
            'prompt' => $validated['topic'],
            'content' => $generatedText,
            'credits_used' => $cost,
            'status' => 'completed',
            'metadata' => json_encode($validated),
            'created_at' => now()
        ]);

        return response()->json([
            'success' => true,
            'id' => $generationId,
            'content' => $generatedText,
            'credits_used' => $cost,
            'credits_remaining' => $user->credits_balance
        ]);
    }

    // Récupérer l'historique des textes
    public function getTextHistory(Request $request)
    {
        $user = $request->user();

        $history = DB::table('generations')
            ->where('user_id', $user->id)
            ->where('type', 'text')
            ->orderBy('created_at', 'desc')
            ->get();

        return response()->json(['data' => $history]);
    }

    // Supprimer un texte
    public function deleteText($id, Request $request)
    {
        $user = $request->user();

        $deleted = DB::table('generations')
            ->where('id', $id)
            ->where('user_id', $user->id)
            ->delete();

        return response()->json(['success' => $deleted]);
    }

    // Récupérer l'historique des images
    public function getImageHistory(Request $request)
    {
        $user = $request->user();

        $history = DB::table('generations')
            ->where('user_id', $user->id)
            ->where('type', 'image')
            ->orderBy('created_at', 'desc')
            ->get();

        return response()->json(['data' => $history]);
    }

    // Supprimer une image
    public function deleteImage($id, Request $request)
    {
        $user = $request->user();

        $deleted = DB::table('generations')
            ->where('id', $id)
            ->where('user_id', $user->id)
            ->delete();

        return response()->json(['success' => $deleted]);
    }

    // Génération d'image
    public function generateImage(Request $request)
    {
        $user = $request->user();

        $costs = ['standard' => 5, 'hd' => 10, 'ultra' => 20];
        $cost = $costs[$request->quality] ?? 5;

        if ($user->credits_balance < $cost) {
            return response()->json(['error' => 'Crédits insuffisants'], 402);
        }

        // Simulation (à remplacer par appel réel)
        $imageUrl = 'https://picsum.photos/1024/1024?random=' . time();

        $user->credits_balance -= $cost;
        $user->credits_used += $cost;
        $user->save();

        $generationId = DB::table('generations')->insertGetId([
            'user_id' => $user->id,
            'type' => 'image',
            'prompt' => $request->prompt,
            'content' => $imageUrl,
            'credits_used' => $cost,
            'status' => 'completed',
            'metadata' => json_encode($request->all()),
            'created_at' => now()
        ]);

        return response()->json([
            'success' => true,
            'id' => $generationId,
            'images' => [['id' => $generationId, 'url' => $imageUrl]],
            'credits_remaining' => $user->credits_balance
        ]);
    }
}
