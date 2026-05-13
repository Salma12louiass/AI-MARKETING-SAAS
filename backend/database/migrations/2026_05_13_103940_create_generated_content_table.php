<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('generated_content', function (Blueprint $table) {
            $table->id();
            $table->bigInteger('tenant_id');
            $table->bigInteger('user_id');
            $table->bigInteger('campaign_id')->nullable();
            $table->string('type', 50);
            $table->string('service', 50);
            $table->string('model')->nullable();
            $table->text('prompt');
            $table->text('result')->nullable();
            $table->string('result_url', 500)->nullable();
            $table->jsonb('metadata')->default('{}');
            $table->integer('credits_used');
            $table->integer('generation_time_ms')->nullable();
            $table->string('status', 50)->default('processing');
            $table->text('error_message')->nullable();
            $table->timestamps();

            $table->foreign('tenant_id')->references('id')->on('tenants')->onDelete('cascade');
            $table->foreign('user_id')->references('id')->on('users')->onDelete('cascade');
            $table->foreign('campaign_id')->references('id')->on('campaigns')->onDelete('set null');
            $table->index('tenant_id');
            $table->index('user_id');
            $table->index('type');
            $table->index('service');
            $table->index('status');
            $table->index('created_at');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('generated_content');
    }
};