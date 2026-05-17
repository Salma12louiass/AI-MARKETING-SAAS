<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\File;

class SyncClonedVoices extends Command
{
    protected $signature = 'voices:sync';
    protected $description = 'Synchroniser les voix clonées entre Laravel et voice-gen';

    public function handle()
    {
        $voiceGenDir = 'C:/Users/r/Desktop/ai-marketing-saas/services/voice-gen/voice_clones';

        if (!File::exists($voiceGenDir)) {
            $this->error("Dossier voice_clones non trouvé: $voiceGenDir");
            return;
        }

        $files = File::files($voiceGenDir);
        $existingIds = [];

        foreach ($files as $file) {
            $voiceId = $file->getFilenameWithoutExtension();
            $existingIds[] = $voiceId;

            // Vérifier si la voix existe dans la base
            $exists = DB::table('cloned_voices')->where('voice_id', $voiceId)->exists();

            if (!$exists) {
                $this->info("Ajout de la voix: $voiceId");
                DB::table('cloned_voices')->insert([
                    'user_id' => 3, // ID de l'utilisateur
                    'name' => 'Voix synchronisée',
                    'voice_id' => $voiceId,
                    'created_at' => now(),
                    'updated_at' => now()
                ]);
            }
        }

        $this->info("Synchronisation terminée. " . count($existingIds) . " voix trouvées.");
    }
}
