<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('users', function (Blueprint $table) {
            if (!Schema::hasColumn('users', 'subscription_renewal_date')) {
                $table->timestamp('subscription_renewal_date')->nullable();
            }
            if (!Schema::hasColumn('users', 'credits_balance')) {
                $table->integer('credits_balance')->default(0);
            }
            if (!Schema::hasColumn('users', 'credits_used')) {
                $table->integer('credits_used')->default(0);
            }
            if (!Schema::hasColumn('users', 'subscription_plan')) {
                $table->string('subscription_plan')->nullable();
            }
            if (!Schema::hasColumn('users', 'subscription_status')) {
                $table->string('subscription_status')->default('inactive');
            }
            if (!Schema::hasColumn('users', 'stripe_customer_id')) {
                $table->string('stripe_customer_id')->nullable();
            }
            if (!Schema::hasColumn('users', 'stripe_subscription_id')) {
                $table->string('stripe_subscription_id')->nullable();
            }
        });
    }

    public function down(): void
    {
        Schema::table('users', function (Blueprint $table) {
            $table->dropColumn([
                'subscription_renewal_date',
                'credits_balance',
                'credits_used',
                'subscription_plan',
                'subscription_status',
                'stripe_customer_id',
                'stripe_subscription_id'
            ]);
        });
    }
};
