<?php

namespace App\Core\Middleware;

use Closure;
use App\Models\Tenant;
use App\Core\Exceptions\TenantNotFoundException;

class TenantMiddleware
{
    public function handle($request, Closure $next)
    {
        $subdomain = $request->route('subdomain') ?? $request->getHost();

        $tenant = Tenant::where('subdomain', $subdomain)
            ->orWhere('domain', $subdomain)
            ->first();

        if (!$tenant) {
            throw new TenantNotFoundException("Tenant '{$subdomain}' not found");
        }

        $request->merge(['tenant' => $tenant]);
        app()->instance('tenant', $tenant);

        return $next($request);
    }
}