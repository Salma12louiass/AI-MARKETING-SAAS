<?php

namespace App\Modules\Dashboard\Controllers;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;

class DashboardController extends Controller
{
    /**
     * Récupérer toutes les statistiques du tableau de bord
     */
    public function getStats(Request $request)
    {
        $user = $request->user();

        // Crédits utilisés ce mois-ci
        $creditsUsedThisMonth = DB::table('generations')
            ->where('user_id', $user->id)
            ->whereMonth('created_at', now()->month)
            ->sum('credits_used');

        // Crédits utilisés le mois dernier
        $creditsUsedLastMonth = DB::table('generations')
            ->where('user_id', $user->id)
            ->whereMonth('created_at', now()->subMonth()->month)
            ->sum('credits_used');

        $creditsGrowth = $creditsUsedLastMonth > 0
            ? round((($creditsUsedThisMonth - $creditsUsedLastMonth) / $creditsUsedLastMonth) * 100)
            : 0;

        // Total des générations
        $totalGenerations = DB::table('generations')
            ->where('user_id', $user->id)
            ->count();

        // Générations le mois dernier
        $lastMonthGenerations = DB::table('generations')
            ->where('user_id', $user->id)
            ->whereMonth('created_at', now()->subMonth()->month)
            ->count();

        $generationsGrowth = $lastMonthGenerations > 0
            ? round((($totalGenerations - $lastMonthGenerations) / $lastMonthGenerations) * 100)
            : 0;

        // Campagnes actives (à adapter selon votre structure)
        $activeCampaigns = DB::table('campaigns')
            ->where('user_id', $user->id)
            ->where('status', 'active')
            ->count();

        $lastMonthCampaigns = DB::table('campaigns')
            ->where('user_id', $user->id)
            ->where('status', 'active')
            ->whereMonth('created_at', now()->subMonth()->month)
            ->count();

        $campaignsGrowth = $lastMonthCampaigns > 0
            ? round((($activeCampaigns - $lastMonthCampaigns) / $lastMonthCampaigns) * 100)
            : 0;

        // ROI (simulé avec les crédits utilisés vs générations)
        $totalSpent = DB::table('transactions')
            ->where('user_id', $user->id)
            ->where('status', 'completed')
            ->sum('amount');

        $estimatedValue = $totalGenerations * 10; // Valeur estimée par génération
        $roi = $totalSpent > 0 ? round(($estimatedValue / $totalSpent) * 100) : 0;

        $lastMonthSpent = DB::table('transactions')
            ->where('user_id', $user->id)
            ->where('status', 'completed')
            ->whereMonth('created_at', now()->subMonth()->month)
            ->sum('amount');

        $roiGrowth = $lastMonthSpent > 0 ? round((($totalSpent - $lastMonthSpent) / $lastMonthSpent) * 100) : 0;

        return response()->json([
            'creditsUsed' => $creditsUsedThisMonth,
            'creditsGrowth' => $creditsGrowth,
            'totalGenerations' => $totalGenerations,
            'generationsGrowth' => $generationsGrowth,
            'activeCampaigns' => $activeCampaigns,
            'campaignsGrowth' => $campaignsGrowth,
            'roi' => $roi,
            'roiGrowth' => $roiGrowth
        ]);
    }

    /**
     * Graphique d'utilisation des crédits (7 derniers jours)
     */
    public function getUsageChart(Request $request)
    {
        $user = $request->user();

        $data = [];
        for ($i = 6; $i >= 0; $i--) {
            $date = now()->subDays($i);
            $credits = DB::table('generations')
                ->where('user_id', $user->id)
                ->whereDate('created_at', $date->toDateString())
                ->sum('credits_used');

            $data[] = [
                'date' => $date->format('D'),
                'full_date' => $date->format('Y-m-d'),
                'credits' => (int) $credits
            ];
        }

        return response()->json($data);
    }

    /**
     * Répartition par type de génération
     */
    public function getGenerationTypes(Request $request)
    {
        $user = $request->user();

        $types = DB::table('generations')
            ->where('user_id', $user->id)
            ->select('type', DB::raw('count(*) as count'))
            ->groupBy('type')
            ->get();

        $total = $types->sum('count');

        $icons = [
            'voice' => '🎤',
            'image' => '🎨',
            'video' => '🎥',
            'text' => '📝',
            'transcription' => '📋',
        ];

        $names = [
            'voice' => 'Générations vocales',
            'image' => 'Images IA',
            'video' => 'Vidéos IA',
            'text' => 'Textes IA',
            'transcription' => 'Transcriptions',
        ];

        $result = [];
        foreach ($types as $type) {
            $result[] = [
                'name' => $names[$type->type] ?? $type->type,
                'icon' => $icons[$type->type] ?? '📊',
                'count' => $type->count,
                'percentage' => $total > 0 ? round(($type->count / $total) * 100) : 0
            ];
        }

        // Ajouter les clonages et nettoyages s'ils existent
        $cloneCount = DB::table('cloned_voices')
            ->where('user_id', $user->id)
            ->count();

        if ($cloneCount > 0) {
            $result[] = [
                'name' => 'Clonages vocaux',
                'icon' => '🎭',
                'count' => $cloneCount,
                'percentage' => $total > 0 ? round(($cloneCount / ($total + $cloneCount)) * 100) : 0
            ];
        }

        return response()->json($result);
    }

    /**
     * Récupérer toutes les activités (générations, clonages, etc.)
     */
    public function getActivities(Request $request)
    {
        $user = $request->user();
        $page = $request->input('page', 1);
        $limit = $request->input('limit', 20);
        $offset = ($page - 1) * $limit;
        $type = $request->input('type');

        // Récupérer les générations
        $query = DB::table('generations')
            ->where('user_id', $user->id);

        if ($type && $type !== 'all') {
            $query->where('type', $type);
        }

        $generations = $query
            ->orderBy('created_at', 'desc')
            ->skip($offset)
            ->take($limit)
            ->get()
            ->map(function ($item) {
                return [
                    'id' => $item->id,
                    'type' => $item->type,
                    'prompt' => $item->prompt,
                    'content' => $item->content,
                    'credits_used' => $item->credits_used,
                    'created_at' => $item->created_at,
                    'source' => 'generation',
                    'status' => $item->status,
                    'model' => $item->model ?? null
                ];
            });

        // Récupérer les clonages vocaux
        $clones = DB::table('cloned_voices')
            ->where('user_id', $user->id)
            ->orderBy('created_at', 'desc')
            ->skip($offset)
            ->take($limit)
            ->get()
            ->map(function ($item) {
                return [
                    'id' => 'clone_' . $item->id,
                    'type' => 'clone',
                    'name' => $item->name,
                    'voice_id' => $item->voice_id,
                    'credits_used' => 50,
                    'created_at' => $item->created_at,
                    'source' => 'clone',
                    'status' => 'completed'
                ];
            });

        // Récupérer les nettoyages audio (depuis generations avec type 'clean')
        $cleans = DB::table('generations')
            ->where('user_id', $user->id)
            ->where('type', 'clean')
            ->orderBy('created_at', 'desc')
            ->skip($offset)
            ->take($limit)
            ->get()
            ->map(function ($item) {
                return [
                    'id' => $item->id,
                    'type' => 'clean',
                    'credits_used' => $item->credits_used,
                    'created_at' => $item->created_at,
                    'source' => 'generation',
                    'status' => 'completed'
                ];
            });

        // Fusionner toutes les activités
        $allActivities = $generations->concat($clones)->concat($cleans);

        // Trier par date
        $sortedActivities = $allActivities->sortByDesc('created_at')->values();

        return response()->json($sortedActivities);
    }

    /**
     * Supprimer une activité
     */
    public function deleteActivity($id, Request $request)
    {
        $user = $request->user();

        // Vérifier si c'est une génération
        if (is_numeric($id)) {
            $deleted = DB::table('generations')
                ->where('id', $id)
                ->where('user_id', $user->id)
                ->delete();

            if ($deleted) {
                return response()->json(['success' => true, 'message' => 'Activité supprimée']);
            }
        }

        // Vérifier si c'est un clone (id commence par 'clone_')
        if (strpos($id, 'clone_') === 0) {
            $cloneId = str_replace('clone_', '', $id);
            $deleted = DB::table('cloned_voices')
                ->where('id', $cloneId)
                ->where('user_id', $user->id)
                ->delete();

            if ($deleted) {
                return response()->json(['success' => true, 'message' => 'Voix clonée supprimée']);
            }
        }

        return response()->json(['success' => false, 'message' => 'Activité non trouvée'], 404);
    }

    /**
     * Récupérer les détails d'une activité
     */
    public function getActivityDetails($id, Request $request)
    {
        $user = $request->user();

        // Chercher dans generations
        $activity = DB::table('generations')
            ->where('id', $id)
            ->where('user_id', $user->id)
            ->first();

        if ($activity) {
            return response()->json([
                'id' => $activity->id,
                'type' => $activity->type,
                'prompt' => $activity->prompt,
                'content' => $activity->content,
                'credits_used' => $activity->credits_used,
                'created_at' => $activity->created_at,
                'metadata' => json_decode($activity->metadata ?? '{}')
            ]);
        }

        return response()->json(['error' => 'Activité non trouvée'], 404);
    }

    /**
     * Statistiques par mois
     */
    public function getMonthlyStats(Request $request)
    {
        $user = $request->user();
        $months = $request->input('months', 6);

        $data = [];
        for ($i = $months - 1; $i >= 0; $i--) {
            $date = now()->subMonths($i);
            $monthStart = $date->copy()->startOfMonth();
            $monthEnd = $date->copy()->endOfMonth();

            $generations = DB::table('generations')
                ->where('user_id', $user->id)
                ->whereBetween('created_at', [$monthStart, $monthEnd])
                ->count();

            $creditsUsed = DB::table('generations')
                ->where('user_id', $user->id)
                ->whereBetween('created_at', [$monthStart, $monthEnd])
                ->sum('credits_used');

            $data[] = [
                'month' => $date->format('M Y'),
                'generations' => $generations,
                'credits_used' => (int) $creditsUsed
            ];
        }

        return response()->json($data);
    }
}
