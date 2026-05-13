<?php

namespace App\Modules\AI\Controllers;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;

class VoiceController extends Controller
{
    private $voiceGenUrl = 'http://localhost:8003/api/v1';

    /**
     * Récupérer toutes les voix disponibles
     */
    public function getVoices(Request $request)
    {
        try {
            $response = Http::timeout(10)->get($this->voiceGenUrl . '/voices');

            if ($response->successful()) {
                $data = $response->json();
                $voices = [];

                // Voix par défaut
                if (isset($data['default_voices'])) {
                    foreach ($data['default_voices'] as $voice) {
                        $voices[] = [
                            'id' => $voice['name'],
                            'name' => $this->getVoiceDisplayName($voice['name']),
                            'gender' => $voice['gender'] ?? 'Neutre',
                            'language' => $this->getVoiceLanguage($voice['name']),
                            'type' => 'default'
                        ];
                    }
                }

                return response()->json(['success' => true, 'voices' => $voices]);
            }

            // Fallback
            return response()->json([
                'success' => true,
                'voices' => $this->getDefaultVoices()
            ]);

        } catch (\Exception $e) {
            Log::error('Erreur getVoices: ' . $e->getMessage());
            return response()->json([
                'success' => true,
                'voices' => $this->getDefaultVoices()
            ]);
        }
    }

    /**
     * Générer un audio (Text-to-Speech)
     */
    public function generate(Request $request)
    {
        $user = $request->user();

        $request->validate([
            'text' => 'required|string|min:1|max:5000',
            'voice' => 'required|string',
            'voice_type' => 'string|in:default,cloned',
            'custom_voice_id' => 'nullable|string'
        ]);

        $cost = 10;

        if ($user->credits_balance < $cost) {
            return response()->json(['success' => false, 'error' => 'Crédits insuffisants'], 402);
        }

        try {
            // Appel au service voice-gen
            $response = Http::timeout(60)->post($this->voiceGenUrl . '/generate', [
                'text' => $request->text,
                'voice' => $request->voice,
                'voice_type' => $request->voice_type ?? 'default',
                'custom_voice_id' => $request->custom_voice_id ?? null
            ]);

            if (!$response->successful()) {
                return response()->json(['success' => false, 'error' => 'Erreur voice-gen'], 500);
            }

            $audioContent = $response->body();

            // Sauvegarde
            $filename = 'voice_' . time() . '_' . uniqid() . '.mp3';
            $path = storage_path('app/public/voices/' . $filename);

            if (!file_exists(dirname($path))) {
                mkdir(dirname($path), 0755, true);
            }

            file_put_contents($path, $audioContent);
            $audioUrl = asset('storage/voices/' . $filename);

            // Déduire les crédits
            $user->credits_balance -= $cost;
            $user->credits_used += $cost;
            $user->save();

            // Historique
            DB::table('generations')->insert([
                'user_id' => $user->id,
                'type' => 'voice',
                'prompt' => substr($request->text, 0, 200),
                'content' => $audioUrl,
                'model' => $request->voice,
                'credits_used' => $cost,
                'status' => 'completed',
                'created_at' => now()
            ]);

            return response()->json([
                'success' => true,
                'audio_url' => $audioUrl,
                'credits_used' => $cost,
                'credits_remaining' => $user->credits_balance
            ]);

        } catch (\Exception $e) {
            Log::error('Erreur generate: ' . $e->getMessage());
            return response()->json(['success' => false, 'error' => $e->getMessage()], 500);
        }
    }

    /**
     * Transcrire un audio (Speech-to-Text)
     */
    public function transcribe(Request $request)
    {
        $user = $request->user();

        $request->validate([
            'audio' => 'required|file|mimes:mp3,wav,m4a,ogg|max:20480'
        ]);

        $cost = 5;

        if ($user->credits_balance < $cost) {
            return response()->json(['success' => false, 'error' => 'Crédits insuffisants'], 402);
        }

        try {
            $audioFile = $request->file('audio');

            $response = Http::timeout(60)->attach(
                'file',
                file_get_contents($audioFile->path()),
                $audioFile->getClientOriginalName()
            )->post($this->voiceGenUrl . '/transcribe');

            if (!$response->successful()) {
                return response()->json(['success' => false, 'error' => 'Erreur transcription'], 500);
            }

            $result = $response->json();
            $transcript = $result['transcript'] ?? $result['text'] ?? '';

            $user->credits_balance -= $cost;
            $user->credits_used += $cost;
            $user->save();

            DB::table('generations')->insert([
                'user_id' => $user->id,
                'type' => 'transcription',
                'content' => $transcript,
                'credits_used' => $cost,
                'status' => 'completed',
                'created_at' => now()
            ]);

            return response()->json([
                'success' => true,
                'transcript' => $transcript,
                'credits_remaining' => $user->credits_balance
            ]);

        } catch (\Exception $e) {
            Log::error('Erreur transcribe: ' . $e->getMessage());
            return response()->json(['success' => false, 'error' => $e->getMessage()], 500);
        }
    }

    /**
     * Cloner une voix
     */
    public function cloneVoice(Request $request)
    {
        $user = $request->user();

        $request->validate([
            'audio' => 'required|file|mimes:mp3,wav,m4a|max:15360',
            'name' => 'required|string|max:100'
        ]);

        $cost = 50;

        if ($user->credits_balance < $cost) {
            return response()->json(['success' => false, 'error' => 'Crédits insuffisants'], 402);
        }

        try {
            $audioFile = $request->file('audio');

            $response = Http::timeout(120)->attach(
                'audio_file',
                file_get_contents($audioFile->path()),
                $audioFile->getClientOriginalName()
            )->post($this->voiceGenUrl . '/clone/upload', [
                'voice_name' => $request->name,
                'speaker_name' => $user->name ?? 'Utilisateur'
            ]);

            if (!$response->successful()) {
                return response()->json(['success' => false, 'error' => 'Erreur clonage'], 500);
            }

            $result = $response->json();

            $user->credits_balance -= $cost;
            $user->credits_used += $cost;
            $user->save();

            DB::table('cloned_voices')->insert([
                'user_id' => $user->id,
                'name' => $request->name,
                'voice_id' => $result['voice_id'] ?? uniqid(),
                'created_at' => now()
            ]);

            return response()->json([
                'success' => true,
                'voice_id' => $result['voice_id'],
                'message' => 'Voix clonée avec succès',
                'credits_remaining' => $user->credits_balance
            ]);

        } catch (\Exception $e) {
            Log::error('Erreur cloneVoice: ' . $e->getMessage());
            return response()->json(['success' => false, 'error' => $e->getMessage()], 500);
        }
    }

    /**
     * Récupérer les voix clonées
     */
    public function getClonedVoices(Request $request)
    {
        $user = $request->user();

        $clonedVoices = DB::table('cloned_voices')
            ->where('user_id', $user->id)
            ->get();

        return response()->json(['success' => true, 'voices' => $clonedVoices]);
    }

    /**
     * Nettoyer un audio
     */
    public function cleanAudio(Request $request)
    {
        $user = $request->user();

        $request->validate([
            'audio' => 'required|file|mimes:mp3,wav|max:20480'
        ]);

        $cost = 3;

        if ($user->credits_balance < $cost) {
            return response()->json(['success' => false, 'error' => 'Crédits insuffisants'], 402);
        }

        try {
            $audioFile = $request->file('audio');

            $response = Http::timeout(60)->attach(
                'file',
                file_get_contents($audioFile->path()),
                $audioFile->getClientOriginalName()
            )->post($this->voiceGenUrl . '/clean');

            if (!$response->successful()) {
                return response()->json(['success' => false, 'error' => 'Erreur nettoyage'], 500);
            }

            $cleanedAudio = $response->body();

            $filename = 'cleaned_' . time() . '_' . uniqid() . '.wav';
            $path = storage_path('app/public/cleaned/' . $filename);

            if (!file_exists(dirname($path))) {
                mkdir(dirname($path), 0755, true);
            }

            file_put_contents($path, $cleanedAudio);
            $audioUrl = asset('storage/cleaned/' . $filename);

            $user->credits_balance -= $cost;
            $user->credits_used += $cost;
            $user->save();

            return response()->json([
                'success' => true,
                'audio_url' => $audioUrl,
                'credits_remaining' => $user->credits_balance
            ]);

        } catch (\Exception $e) {
            Log::error('Erreur cleanAudio: ' . $e->getMessage());
            return response()->json(['success' => false, 'error' => $e->getMessage()], 500);
        }
    }

    /**
     * Historique des générations
     */
    public function getHistory(Request $request)
    {
        $user = $request->user();

        $history = DB::table('generations')
            ->where('user_id', $user->id)
            ->whereIn('type', ['voice', 'transcription'])
            ->orderBy('created_at', 'desc')
            ->get();

        return response()->json(['success' => true, 'data' => $history]);
    }

    // ==================== MÉTHODES PRIVÉES ====================

    private function getDefaultVoices()
    {
        return [
            ['id' => 'fr-FR-DeniseNeural', 'name' => 'Denise', 'gender' => 'Femme', 'language' => 'Français', 'type' => 'default'],
            ['id' => 'fr-FR-HenriNeural', 'name' => 'Henri', 'gender' => 'Homme', 'language' => 'Français', 'type' => 'default'],
            ['id' => 'en-US-JennyNeural', 'name' => 'Jenny', 'gender' => 'Femme', 'language' => 'Anglais', 'type' => 'default'],
            ['id' => 'en-US-GuyNeural', 'name' => 'Guy', 'gender' => 'Homme', 'language' => 'Anglais', 'type' => 'default'],
            ['id' => 'es-ES-ElviraNeural', 'name' => 'Elvira', 'gender' => 'Femme', 'language' => 'Espagnol', 'type' => 'default'],
            ['id' => 'de-DE-KatjaNeural', 'name' => 'Katja', 'gender' => 'Femme', 'language' => 'Allemand', 'type' => 'default'],
        ];
    }

    private function getVoiceDisplayName($voiceId)
    {
        $names = [
            'DeniseNeural' => 'Denise',
            'HenriNeural' => 'Henri',
            'JennyNeural' => 'Jenny',
            'GuyNeural' => 'Guy',
            'ElviraNeural' => 'Elvira',
            'KatjaNeural' => 'Katja',
        ];

        foreach ($names as $key => $name) {
            if (strpos($voiceId, $key) !== false) {
                return $name;
            }
        }
        return str_replace('Neural', '', basename($voiceId));
    }

    private function getVoiceLanguage($voiceId)
    {
        if (strpos($voiceId, 'fr-FR') === 0) return 'Français';
        if (strpos($voiceId, 'en-US') === 0) return 'Anglais (US)';
        if (strpos($voiceId, 'en-GB') === 0) return 'Anglais (UK)';
        if (strpos($voiceId, 'es-ES') === 0) return 'Espagnol';
        if (strpos($voiceId, 'de-DE') === 0) return 'Allemand';
        if (strpos($voiceId, 'it-IT') === 0) return 'Italien';
        if (strpos($voiceId, 'ar-EG') === 0) return 'Arabe';
        return 'Autre';
    }
}
