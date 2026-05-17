<?php
// database/migrations/2024_01_01_000001_create_image_generations_table.php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

class CreateImageGenerationsTable extends Migration
{
    public function up()
    {
        Schema::create('image_generations', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->onDelete('cascade');
            $table->text('prompt');
            $table->string('style')->default('realistic');
            $table->string('quality')->default('standard');
            $table->string('size')->default('512x512');
            $table->string('image_url')->nullable();
            $table->longText('image_base64')->nullable();
            $table->integer('width')->nullable();
            $table->integer('height')->nullable();
            $table->string('model')->default('stable-diffusion-1.5');
            $table->integer('credits_cost')->default(5);
            $table->string('status')->default('pending');
            $table->integer('progress')->default(0);
            $table->integer('generation_time_ms')->default(0);
            $table->json('metadata')->nullable();
            $table->timestamps();

            $table->index(['user_id', 'created_at']);
            $table->index('status');
        });
    }

    public function down()
    {
        Schema::dropIfExists('image_generations');
    }
}
