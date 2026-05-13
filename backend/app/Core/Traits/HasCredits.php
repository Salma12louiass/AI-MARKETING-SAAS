<?php

namespace App\Core\Traits;

use App\Models\CreditTransaction;
use App\Core\Exceptions\InsufficientCreditsException;

trait HasCredits
{
    public function getCreditsBalanceAttribute()
    {
        return $this->attributes['credits_balance'] ?? 0;
    }

    public function hasCredits(int $amount): bool
    {
        return $this->credits_balance >= $amount;
    }

    public function deductCredits(int $amount, string $description, array $metadata = []): CreditTransaction
    {
        if (!$this->hasCredits($amount)) {
            throw new InsufficientCreditsException(
                "Insufficient credits. Required: {$amount}, Available: {$this->credits_balance}"
            );
        }

        $this->decrement('credits_balance', $amount);
        $this->increment('credits_used', $amount);

        return CreditTransaction::create([
            'tenant_id' => $this->tenant_id,
            'user_id' => $this->id,
            'type' => 'deduction',
            'amount' => -$amount,
            'balance_after' => $this->fresh()->credits_balance,
            'description' => $description,
            'source_type' => $metadata['source_type'] ?? null,
            'source_id' => $metadata['source_id'] ?? null,
        ]);
    }

    public function addCredits(int $amount, string $description, array $metadata = []): CreditTransaction
    {
        $this->increment('credits_balance', $amount);

        return CreditTransaction::create([
            'tenant_id' => $this->tenant_id,
            'user_id' => $this->id,
            'type' => 'addition',
            'amount' => $amount,
            'balance_after' => $this->fresh()->credits_balance,
            'description' => $description,
            'source_type' => $metadata['source_type'] ?? null,
            'source_id' => $metadata['source_id'] ?? null,
        ]);
    }

    public function creditTransactions()
    {
        return $this->hasMany(CreditTransaction::class);
    }
}