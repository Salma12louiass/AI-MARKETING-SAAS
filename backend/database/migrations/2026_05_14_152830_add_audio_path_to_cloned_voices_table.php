<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('cloned_voices', function (Blueprint $table) {
            if (!Schema::hasColumn('cloned_voices', 'audio_path')) {
                $table->string('audio_path')->nullable();
            }
        });
    }

    public function down(): void
    {
        Schema::table('cloned_voices', function (Blueprint $table) {
            if (Schema::hasColumn('cloned_voices', 'audio_path')) {
                $table->dropColumn('audio_path');
            }
        });
    }
};
