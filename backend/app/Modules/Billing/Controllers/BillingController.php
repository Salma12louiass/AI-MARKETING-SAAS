<?php

namespace App\Modules\Billing\Controllers;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use App\Models\User;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

class BillingController extends Controller
{
    public function getSubscription(Request $request)
    {
        $user = $request->user();

        $plans = [
            1 => ['id' => 1, 'name' => 'Starter', 'price' => 19, 'credits' => 100, 'description' => 'Pour les petits budgets'],
            2 => ['id' => 2, 'name' => 'Professional', 'price' => 49, 'credits' => 500, 'description' => 'Le plus populaire'],
            3 => ['id' => 3, 'name' => 'Enterprise', 'price' => 149, 'credits' => 2000, 'description' => 'Pour les grandes entreprises'],
        ];

        $currentPlanId = $user->subscription_plan ?? 2;
        $plan = $plans[$currentPlanId] ?? $plans[2];

        return response()->json([
            'plan' => $plan,
            'status' => $user->subscription_status ?? 'active',
            'credits_balance' => $user->credits_balance ?? 0
        ]);
    }

    public function getCredits(Request $request)
    {
        $user = $request->user();

        return response()->json([
            'credits' => $user->credits_balance ?? 0,
            'used' => $user->credits_used ?? 0,
            'total' => ($user->credits_balance ?? 0) + ($user->credits_used ?? 0)
        ]);
    }

    public function getCreditPackages(Request $request)
    {
        $packages = [
            ['id' => 1, 'credits' => 100, 'price' => 9, 'popular' => false],
            ['id' => 2, 'credits' => 500, 'price' => 39, 'popular' => true],
            ['id' => 3, 'credits' => 1000, 'price' => 69, 'popular' => false],
            ['id' => 4, 'credits' => 5000, 'price' => 299, 'popular' => false],
        ];

        return response()->json(['packages' => $packages]);
    }

    public function getTransactions(Request $request)
    {
        $user = $request->user();

        // Vérifier si la table transactions existe
        if (Schema::hasTable('transactions')) {
            $transactions = DB::table('transactions')
                ->where('user_id', $user->id)
                ->orderBy('created_at', 'desc')
                ->get()
                ->map(function($transaction) {
                    return [
                        'id' => $transaction->id,
                        'type' => $transaction->type,
                        'description' => $transaction->type === 'subscription'
                            ? "Abonnement {$transaction->plan_name}"
                            : "Achat de {$transaction->credits} crédits",
                        'amount' => $transaction->amount,
                        'status' => $transaction->status,
                        'created_at' => $transaction->created_at
                    ];
                });
        } else {
            $transactions = collect([]);
        }

        return response()->json(['transactions' => $transactions]);
    }

    public function getStats(Request $request)
    {
        $user = $request->user();

        // Crédits utilisés ce mois-ci
        $creditsUsedThisMonth = 0;
        $totalGenerations = 0;
        $growth = 0;
        $totalSpent = 0;

        if (Schema::hasTable('generations')) {
            $creditsUsedThisMonth = DB::table('generations')
                ->where('user_id', $user->id)
                ->whereMonth('created_at', now()->month)
                ->sum('credits_used');

            $totalGenerations = DB::table('generations')
                ->where('user_id', $user->id)
                ->count();

            $lastMonthGenerations = DB::table('generations')
                ->where('user_id', $user->id)
                ->whereMonth('created_at', now()->subMonth()->month)
                ->count();

            $growth = $lastMonthGenerations > 0
                ? round((($totalGenerations - $lastMonthGenerations) / $lastMonthGenerations) * 100)
                : 0;
        }

        if (Schema::hasTable('transactions')) {
            $totalSpent = DB::table('transactions')
                ->where('user_id', $user->id)
                ->where('status', 'completed')
                ->sum('amount');
        }

        return response()->json([
            'credits_used' => $creditsUsedThisMonth,
            'total_generations' => $totalGenerations,
            'growth' => $growth,
            'total_spent' => (float) $totalSpent
        ]);
    }

    public function changeSubscription(Request $request)
    {
        $user = $request->user();
        $planId = $request->plan_id;

        $plans = [
            1 => ['name' => 'Starter', 'price' => 19, 'credits' => 100],
            2 => ['name' => 'Professional', 'price' => 49, 'credits' => 500],
            3 => ['name' => 'Enterprise', 'price' => 149, 'credits' => 2000],
        ];

        if (!isset($plans[$planId])) {
            return response()->json(['error' => 'Plan invalide'], 400);
        }

        $plan = $plans[$planId];

        // Mettre à jour l'utilisateur
        $user->subscription_plan = (string) $planId;
        $user->subscription_status = 'active';
        $user->save();

        // Ajouter les crédits mensuels
        $user->credits_balance = ($user->credits_balance ?? 0) + $plan['credits'];
        $user->save();

        // Enregistrer la transaction si la table existe
        if (Schema::hasTable('transactions')) {
            DB::table('transactions')->insert([
                'user_id' => $user->id,
                'type' => 'subscription',
                'plan_id' => $planId,
                'plan_name' => $plan['name'],
                'credits' => $plan['credits'],
                'amount' => $plan['price'],
                'status' => 'completed',
                'created_at' => now()
            ]);
        }

        return response()->json([
            'success' => true,
            'message' => "Plan {$plan['name']} activé avec succès",
            'plan' => $plan,
            'credits_balance' => $user->credits_balance
        ]);
    }

    public function purchaseCredits(Request $request)
    {
        $user = $request->user();
        $packageId = $request->package_id;

        $packages = [
            1 => ['credits' => 100, 'price' => 9],
            2 => ['credits' => 500, 'price' => 39],
            3 => ['credits' => 1000, 'price' => 69],
            4 => ['credits' => 5000, 'price' => 299],
        ];

        if (!isset($packages[$packageId])) {
            return response()->json(['error' => 'Package invalide'], 400);
        }

        $package = $packages[$packageId];

        // Ajouter les crédits
        $user->credits_balance = ($user->credits_balance ?? 0) + $package['credits'];
        $user->save();

        // Enregistrer la transaction si la table existe
        if (Schema::hasTable('transactions')) {
            DB::table('transactions')->insert([
                'user_id' => $user->id,
                'type' => 'credits',
                'package_id' => $packageId,
                'credits' => $package['credits'],
                'amount' => $package['price'],
                'status' => 'completed',
                'created_at' => now()
            ]);
        }

        return response()->json([
            'success' => true,
            'message' => "{$package['credits']} crédits ajoutés",
            'credits_balance' => $user->credits_balance
        ]);
    }
}
