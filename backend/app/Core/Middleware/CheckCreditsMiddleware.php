<?php

namespace App\Core\Middleware;

use Closure;
use App\Core\Exceptions\InsufficientCreditsException;

class CheckCreditsMiddleware
{
    public function handle($request, Closure $next, $credits)
    {
        $user = auth()->user();

        if (!$user || !$user->hasCredits((int) $credits)) {
            throw new InsufficientCreditsException(
                "Insufficient credits. Required: {$credits}, Available: " . ($user->credits_balance ?? 0)
            );
        }

        return $next($request);
    }
}