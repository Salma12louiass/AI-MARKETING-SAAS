<?php

namespace App\Services;

use App\Models\User;
use App\Models\Tenant;
use App\Models\CreditTransaction;
use App\Core\Exceptions\InsufficientCreditsException;
use Illuminate\Support\Facades\DB;

class CreditService
{
    public function getBalance(User $user): int
    {
        return $user->credits_balance;
    }

    public function hasCredits(User $user, int $amount): bool
    {
        return $user->credits_balance >= $amount;
    }

    public function deductCredits(User $user, int $amount, string $description, array $metadata = []): CreditTransaction
    {
        if (!$this->hasCredits($user, $amount)) {
            throw new InsufficientCreditsException(
                "Insufficient credits. Required: {$amount}, Available: {$user->credits_balance}"
            );
        }

        return DB::transaction(function () use ($user, $amount, $description, $metadata) {
            $user->decrement('credits_balance', $amount);
            $user->increment('credits_used', $amount);

            return CreditTransaction::create([
                'tenant_id' => $user->tenant_id,
                'user_id' => $user->id,
                'type' => 'deduction',
                'amount' => -$amount,
                'balance_after' => $user->fresh()->credits_balance,
                'description' => $description,
                'source_type' => $metadata['source_type'] ?? null,
                'source_id' => $metadata['source_id'] ?? null,
            ]);
        });
    }

    public function addCredits(User $user, int $amount, string $description, array $metadata = []): CreditTransaction
    {
        return DB::transaction(function () use ($user, $amount, $description, $metadata) {
            $user->increment('credits_balance', $amount);

            return CreditTransaction::create([
                'tenant_id' => $user->tenant_id,
                'user_id' => $user->id,
                'type' => 'addition',
                'amount' => $amount,
                'balance_after' => $user->fresh()->credits_balance,
                'description' => $description,
                'source_type' => $metadata['source_type'] ?? null,
                'source_id' => $metadata['source_id'] ?? null,
            ]);
        });
    }

    public function addCreditsToTenant(Tenant $tenant, int $amount, string $description): void
    {
        foreach ($tenant->users as $user) {
            $this->addCredits($user, $amount, $description, [
                'source_type' => 'tenant_credits',
                'tenant_id' => $tenant->id,
            ]);
        }
    }
}