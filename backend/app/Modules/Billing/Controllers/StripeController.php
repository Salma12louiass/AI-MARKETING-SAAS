<?php

namespace App\Modules\Billing\Controllers;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use App\Models\User;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

class StripeController extends Controller
{
    // Mode développement - Simulation de paiement
    public function createSubscriptionSession(Request $request)
    {
        \Log::info('createSubscriptionSession appelé', ['plan_id' => $request->plan_id]);

        try {
            $user = $request->user();
            if (!$user) {
                return response()->json(['error' => 'Utilisateur non authentifié'], 401);
            }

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

            // Mettre à jour l'abonnement
            $user->subscription_plan = $planId;
            $user->subscription_status = 'active';
            $user->save();

            // Ajouter les crédits mensuels
            $user->credits_balance += $plan['credits'];
            $user->save();

            // Créer la table transactions si elle n'existe pas
            if (!Schema::hasTable('transactions')) {
                // Ignorer l'enregistrement si la table n'existe pas
            } else {
                // Enregistrer la transaction
                DB::table('transactions')->insert([
                    'user_id' => $user->id,
                    'type' => 'subscription',
                    'plan_id' => $planId,
                    'plan_name' => $plan['name'],
                    'amount' => $plan['price'],
                    'credits' => $plan['credits'],
                    'status' => 'completed',
                    'created_at' => now()
                ]);
            }

            \Log::info('Abonnement changé avec succès', ['user_id' => $user->id, 'plan' => $plan['name']]);

            return response()->json([
                'success' => true,
                'url' => env('FRONTEND_URL', 'http://localhost:5173') . '/dashboard/billing?payment_success=true'
            ]);

        } catch (\Exception $e) {
            \Log::error('Erreur createSubscriptionSession: ' . $e->getMessage());
            return response()->json(['error' => $e->getMessage()], 500);
        }
    }

    // Mode développement - Achat de crédits
    public function createCreditPurchaseSession(Request $request)
    {
        \Log::info('createCreditPurchaseSession appelé', ['package_id' => $request->package_id]);

        try {
            $user = $request->user();
            if (!$user) {
                return response()->json(['error' => 'Utilisateur non authentifié'], 401);
            }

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
            $user->credits_balance += $package['credits'];
            $user->save();

            // Enregistrer la transaction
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

            \Log::info('Crédits achetés avec succès', ['user_id' => $user->id, 'credits' => $package['credits']]);

            return response()->json([
                'success' => true,
                'url' => env('FRONTEND_URL', 'http://localhost:5173') . '/dashboard/billing?payment_success=true'
            ]);

        } catch (\Exception $e) {
            \Log::error('Erreur createCreditPurchaseSession: ' . $e->getMessage());
            return response()->json(['error' => $e->getMessage()], 500);
        }
    }

    // Webhook (optionnel)
    public function handleWebhook(Request $request)
    {
        return response()->json(['status' => 'success']);
    }
}
