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
    private $voiceGenUrl = 'http://127.0.0.1:8002/api/v1';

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

                foreach ($data as $language => $voiceList) {
                    foreach ($voiceList as $voice) {
                        $voices[] = [
                            'id' => $voice['id'],
                            'name' => $voice['name'],
                            'gender' => $voice['gender'] ?? 'Neutre',
                            'language' => $language,
                            'type' => 'default'
                        ];
                    }
                }

                return response()->json(['voices' => $voices]);
            }

            return response()->json(['voices' => $this->getDefaultVoices()]);

        } catch (\Exception $e) {
            Log::error('Erreur getVoices: ' . $e->getMessage());
            return response()->json(['voices' => $this->getDefaultVoices()]);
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
            return response()->json(['error' => 'Crédits insuffisants'], 402);
        }

        try {
            $voiceId = $request->voice;
            $voiceType = $request->voice_type;

            // Pour les voix clonées, utiliser le custom_voice_id
            if ($voiceType === 'cloned') {
                if ($request->custom_voice_id) {
                    $voiceId = $request->custom_voice_id;
                } else {
                    $clonedVoice = DB::table('cloned_voices')
                        ->where('user_id', $user->id)
                        ->where('voice_id', $request->voice)
                        ->orWhere('id', $request->voice)
                        ->first();

                    if ($clonedVoice) {
                        $voiceId = $clonedVoice->voice_id;
                    }
                }
            }

            Log::info('TTS Request - Voice ID: ' . $voiceId . ', Type: ' . $voiceType);

            $response = Http::timeout(300)->post($this->voiceGenUrl . '/generate', [
                'text' => $request->text,
                'voice' => $voiceId,
                'voice_type' => $voiceType,
                'custom_voice_id' => $voiceType === 'cloned' ? $voiceId : null
            ]);

            if (!$response->successful()) {
                Log::error('Voice-gen error: ' . $response->body());
                return response()->json(['error' => 'Erreur voice-gen: ' . $response->body()], 500);
            }

            $audioContent = $response->body();

            $filename = 'voice_' . time() . '_' . uniqid() . '.mp3';
            $path = storage_path('app/public/voices/' . $filename);

            if (!file_exists(dirname($path))) {
                mkdir(dirname($path), 0755, true);
            }

            file_put_contents($path, $audioContent);
            $audioUrl = Storage::url('voices/' . $filename);

            $user->credits_balance -= $cost;
            $user->credits_used += $cost;
            $user->save();

            DB::table('generations')->insert([
                'user_id' => $user->id,
                'type' => 'voice',
                'prompt' => substr($request->text, 0, 200),
                'content' => $audioUrl,
                'model' => $voiceId,
                'credits_used' => $cost,
                'status' => 'completed',
                'created_at' => now(),
                'updated_at' => now()
            ]);

            return response()->json([
                'success' => true,
                'audio_url' => $audioUrl,
                'credits_used' => $cost,
                'credits_remaining' => $user->credits_balance
            ]);

        } catch (\Exception $e) {
            Log::error('Generate error: ' . $e->getMessage());
            return response()->json(['error' => $e->getMessage()], 500);
        }
    }

    /**
     * Transcription audio (Speech-to-Text)
     */
    public function transcribe(Request $request)
    {
        $user = $request->user();

        if (!$request->hasFile('audio')) {
            return response()->json(['error' => 'Aucun fichier audio fourni'], 422);
        }

        $audioFile = $request->file('audio');

        $request->validate([
            'audio' => 'required|file|mimes:mp3,wav,m4a,ogg|max:20480'
        ]);

        $cost = 5;

        if ($user->credits_balance < $cost) {
            return response()->json(['error' => 'Crédits insuffisants'], 402);
        }

        try {
            $fileContent = file_get_contents($audioFile->path());

            $response = Http::timeout(60)
                ->attach('file', $fileContent, $audioFile->getClientOriginalName())
                ->post($this->voiceGenUrl . '/transcribe');

            if (!$response->successful()) {
                Log::error('Transcription error: ' . $response->body());
                return response()->json(['error' => 'Erreur lors de la transcription'], 500);
            }

            $result = $response->json();
            $transcript = $result['transcript'] ?? $result['text'] ?? '';

            $user->credits_balance -= $cost;
            $user->credits_used += $cost;
            $user->save();

            DB::table('generations')->insert([
                'user_id' => $user->id,
                'type' => 'transcription',
                'prompt' => 'Transcription audio',
                'content' => $transcript,
                'credits_used' => $cost,
                'status' => 'completed',
                'created_at' => now(),
                'updated_at' => now()
            ]);

            return response()->json([
                'success' => true,
                'transcript' => $transcript,
                'credits_remaining' => $user->credits_balance
            ]);

        } catch (\Exception $e) {
            Log::error('Transcribe error: ' . $e->getMessage());
            return response()->json(['error' => $e->getMessage()], 500);
        }
    }

    /**
     * Cloner une voix
     */
    public function cloneVoice(Request $request)
    {
        $user = $request->user();

        if (!$request->hasFile('audio')) {
            return response()->json(['error' => 'Aucun fichier audio fourni'], 422);
        }

        $audioFile = $request->file('audio');
        $name = $request->input('name');

        if (!$name) {
            return response()->json(['error' => 'Nom de voix requis'], 422);
        }

        $request->validate([
            'audio' => 'required|file|mimes:mp3,wav,m4a,ogg|max:15360',
            'name' => 'required|string|max:100'
        ]);

        $cost = 50;

        if ($user->credits_balance < $cost) {
            return response()->json(['error' => 'Crédits insuffisants'], 402);
        }

        try {
            $fileContent = file_get_contents($audioFile->path());

            // Générer un ID unique pour la voix clonée
            $voiceId = (string) \Illuminate\Support\Str::uuid();

            // Sauvegarder DIRECTEMENT dans le dossier voice_clones de voice-gen
            $voiceGenClonesDir = 'C:/Users/r/Desktop/ai-marketing-saas/services/voice-gen/voice_clones';

            if (!file_exists($voiceGenClonesDir)) {
                mkdir($voiceGenClonesDir, 0755, true);
            }

            $extension = $audioFile->getClientOriginalExtension();
            $allowedExtensions = ['mp3', 'wav', 'm4a', 'ogg'];
            if (!in_array(strtolower($extension), $allowedExtensions)) {
                $extension = 'mp3';
            }

            $voiceFilePath = $voiceGenClonesDir . '/' . $voiceId . '.' . $extension;
            file_put_contents($voiceFilePath, $fileContent);

            Log::info('Voix clonée sauvegardée dans: ' . $voiceFilePath);

            try {
                Http::timeout(10)->post($this->voiceGenUrl . '/clone/upload', [
                    'voice_name' => $name,
                    'speaker_name' => $user->name ?? 'Utilisateur',
                    'voice_id' => $voiceId
                ]);
            } catch (\Exception $e) {
                Log::warning('Erreur appel voice-gen: ' . $e->getMessage());
            }

            $user->credits_balance -= $cost;
            $user->credits_used += $cost;
            $user->save();

            DB::table('cloned_voices')->insert([
                'user_id' => $user->id,
                'name' => $name,
                'voice_id' => $voiceId,
                'created_at' => now(),
                'updated_at' => now()
            ]);

            // Enregistrer l'activité de clonage dans generations
            DB::table('generations')->insert([
                'user_id' => $user->id,
                'type' => 'clone',
                'prompt' => 'Clonage vocal: ' . $name,
                'content' => $voiceId,
                'credits_used' => $cost,
                'status' => 'completed',
                'created_at' => now(),
                'updated_at' => now()
            ]);

            return response()->json([
                'success' => true,
                'voice_id' => $voiceId,
                'message' => 'Voix clonée avec succès',
                'credits_remaining' => $user->credits_balance
            ]);

        } catch (\Exception $e) {
            Log::error('Clone error: ' . $e->getMessage());
            return response()->json(['error' => $e->getMessage()], 500);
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
            ->orderBy('created_at', 'desc')
            ->get();

        return response()->json(['voices' => $clonedVoices]);
    }

    /**
     * Supprimer une voix clonée
     */
    public function deleteClonedVoice($id, Request $request)
    {
        $user = $request->user();

        $clonedVoice = DB::table('cloned_voices')
            ->where('id', $id)
            ->where('user_id', $user->id)
            ->first();

        if (!$clonedVoice) {
            return response()->json(['error' => 'Voix clonée non trouvée'], 404);
        }

        try {
            $voiceGenClonesDir = 'C:/Users/r/Desktop/ai-marketing-saas/services/voice-gen/voice_clones';

            foreach (['.mp3', '.wav', '.ogg', '.m4a'] as $ext) {
                $filePath = $voiceGenClonesDir . '/' . $clonedVoice->voice_id . $ext;
                if (file_exists($filePath)) {
                    unlink($filePath);
                    Log::info('Fichier supprimé: ' . $filePath);
                    break;
                }
            }

            DB::table('cloned_voices')->where('id', $id)->delete();

            return response()->json([
                'success' => true,
                'message' => 'Voix clonée supprimée avec succès'
            ]);

        } catch (\Exception $e) {
            Log::error('Erreur suppression: ' . $e->getMessage());
            return response()->json(['error' => 'Erreur lors de la suppression'], 500);
        }
    }

    /**
     * Nettoyer un audio
     */
    public function cleanAudio(Request $request)
    {
        $user = $request->user();

        if (!$request->hasFile('audio')) {
            return response()->json(['error' => 'Aucun fichier audio fourni'], 422);
        }

        $audioFile = $request->file('audio');

        $request->validate([
            'audio' => 'required|file|mimes:mp3,wav,m4a,ogg|max:20480'
        ]);

        $cost = 3;

        if ($user->credits_balance < $cost) {
            return response()->json(['error' => 'Crédits insuffisants'], 402);
        }

        try {
            $fileContent = file_get_contents($audioFile->path());

            $response = Http::timeout(120)
                ->attach('file', $fileContent, $audioFile->getClientOriginalName())
                ->post($this->voiceGenUrl . '/clean');

            if (!$response->successful()) {
                Log::error('Clean error: ' . $response->body());
                return response()->json(['error' => 'Erreur lors du nettoyage'], 500);
            }

            $cleanedAudio = $response->body();

            $filename = 'cleaned_' . time() . '_' . uniqid() . '.wav';
            $path = storage_path('app/public/cleaned/' . $filename);

            if (!file_exists(dirname($path))) {
                mkdir(dirname($path), 0755, true);
            }

            file_put_contents($path, $cleanedAudio);
            $audioUrl = Storage::url('cleaned/' . $filename);

            $user->credits_balance -= $cost;
            $user->credits_used += $cost;
            $user->save();

            // Enregistrer l'activité de nettoyage dans generations
            DB::table('generations')->insert([
                'user_id' => $user->id,
                'type' => 'clean',
                'prompt' => 'Nettoyage audio: ' . $audioFile->getClientOriginalName(),
                'content' => $audioUrl,
                'credits_used' => $cost,
                'status' => 'completed',
                'created_at' => now(),
                'updated_at' => now()
            ]);

            return response()->json([
                'success' => true,
                'audio_url' => $audioUrl,
                'credits_remaining' => $user->credits_balance
            ]);

        } catch (\Exception $e) {
            Log::error('Clean exception: ' . $e->getMessage());
            return response()->json(['error' => $e->getMessage()], 500);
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
            ->whereIn('type', ['voice', 'transcription', 'clone', 'clean'])
            ->orderBy('created_at', 'desc')
            ->get();

        return response()->json(['data' => $history]);
    }

    /**
     * Supprimer une génération
     */
    public function deleteGeneration($id, Request $request)
    {
        $user = $request->user();

        $deleted = DB::table('generations')
            ->where('id', $id)
            ->where('user_id', $user->id)
            ->delete();

        return response()->json(['success' => $deleted]);
    }

    private function getDefaultVoices()
    {
        return [
            ['id' => 'fr-FR-DeniseNeural', 'name' => 'Denise', 'gender' => 'Femme', 'language' => 'Français', 'type' => 'default'],
            ['id' => 'fr-FR-HenriNeural', 'name' => 'Henri', 'gender' => 'Homme', 'language' => 'Français', 'type' => 'default'],
            ['id' => 'en-US-JennyNeural', 'name' => 'Jenny', 'gender' => 'Femme', 'language' => 'Anglais', 'type' => 'default'],
            ['id' => 'en-US-GuyNeural', 'name' => 'Guy', 'gender' => 'Homme', 'language' => 'Anglais', 'type' => 'default'],
            ['id' => 'ar-EG-SalmaNeural', 'name' => 'Salma', 'gender' => 'Femme', 'language' => 'Arabe', 'type' => 'default'],
        ];
    }
}
