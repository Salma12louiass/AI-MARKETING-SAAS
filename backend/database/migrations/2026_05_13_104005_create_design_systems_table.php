<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('design_systems', function (Blueprint $table) {
            $table->id();
            $table->bigInteger('tenant_id');
            $table->bigInteger('user_id');
            $table->string('name');
            $table->text('description')->nullable();
            $table->string('brand_name')->nullable();
            $table->string('industry', 100)->nullable();
            $table->text('target_audience')->nullable();
            $table->jsonb('brand_values')->nullable();
            $table->jsonb('brand_personality')->nullable();
            $table->jsonb('color_palette')->nullable();
            $table->jsonb('typography')->nullable();
            $table->text('voice_guidelines')->nullable();
            $table->text('tone_guidelines')->nullable();
            $table->jsonb('visual_style')->nullable();
            $table->string('logo_url', 500)->nullable();
            $table->text('generated_from_prompt')->nullable();
            $table->jsonb('metadata')->default('{}');
            $table->boolean('is_active')->default(true);
            $table->timestamps();

            $table->foreign('tenant_id')->references('id')->on('tenants')->onDelete('cascade');
            $table->foreign('user_id')->references('id')->on('users')->onDelete('cascade');
            $table->index('tenant_id');
            $table->index('user_id');
            $table->index('is_active');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('design_systems');
    }
};