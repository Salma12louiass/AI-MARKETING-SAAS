<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('subscriptions', function (Blueprint $table) {
            $table->id();
            $table->bigInteger('tenant_id');
            $table->string('stripe_subscription_id')->unique()->nullable();
            $table->string('stripe_price_id')->nullable();
            $table->string('stripe_customer_id')->nullable();
            $table->string('status', 50);
            $table->string('plan_type', 50);
            $table->integer('credits_per_month');
            $table->decimal('amount', 10, 2);
            $table->string('currency', 10)->default('USD');
            $table->timestamp('trial_ends_at')->nullable();
            $table->timestamp('starts_at');
            $table->timestamp('ends_at')->nullable();
            $table->boolean('cancel_at_period_end')->default(false);
            $table->timestamps();

            $table->foreign('tenant_id')->references('id')->on('tenants')->onDelete('cascade');
            $table->index('tenant_id');
            $table->index('status');
            $table->index('stripe_subscription_id');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('subscriptions');
    }
};