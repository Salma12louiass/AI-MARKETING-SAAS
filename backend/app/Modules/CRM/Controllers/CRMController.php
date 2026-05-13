<?php

namespace App\Modules\CRM\Controllers;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;
use Illuminate\Support\Facades\Validator;

class CRMController extends Controller
{
    // Récupérer tous les leads
    public function getLeads(Request $request)
    {
        $user = $request->user();

        // Vérifier si la table leads existe
        if (!Schema::hasTable('leads')) {
            return response()->json([
                'data' => [],
                'stats' => [
                    'total' => 0,
                    'converted' => 0,
                    'conversion_rate' => 0,
                    'total_value' => 0,
                    'trend' => 0
                ]
            ]);
        }

        $leads = DB::table('leads')
            ->where('user_id', $user->id)
            ->orderBy('created_at', 'desc')
            ->get();

        // Calcul des statistiques
        $totalLeads = $leads->count();
        $convertedLeads = $leads->where('status', 'Gagné')->count();
        $totalValue = $leads->sum('value');
        $conversionRate = $totalLeads > 0 ? round(($convertedLeads / $totalLeads) * 100, 1) : 0;

        // Tendance (comparaison avec mois dernier)
        $lastMonthLeads = DB::table('leads')
            ->where('user_id', $user->id)
            ->whereMonth('created_at', now()->subMonth()->month)
            ->count();

        $trend = $lastMonthLeads > 0
            ? round((($totalLeads - $lastMonthLeads) / $lastMonthLeads) * 100)
            : 0;

        return response()->json([
            'data' => $leads,
            'stats' => [
                'total' => $totalLeads,
                'converted' => $convertedLeads,
                'conversion_rate' => $conversionRate,
                'total_value' => $totalValue,
                'trend' => $trend
            ]
        ]);
    }

    // Créer un nouveau lead
    public function createLead(Request $request)
    {
        $user = $request->user();

        $validator = Validator::make($request->all(), [
            'name' => 'required|string|max:255',
            'email' => 'required|email|max:255',
            'phone' => 'nullable|string|max:50',
            'company' => 'nullable|string|max:255',
            'status' => 'required|string|in:Nouveau,Contacté,Négociation,Gagné,Perdu'
        ]);

        if ($validator->fails()) {
            return response()->json(['errors' => $validator->errors()], 422);
        }

        // Créer la table si elle n'existe pas
        if (!Schema::hasTable('leads')) {
            $this->createLeadsTable();
        }

        $leadId = DB::table('leads')->insertGetId([
            'user_id' => $user->id,
            'name' => $request->name,
            'email' => $request->email,
            'phone' => $request->phone,
            'company' => $request->company,
            'status' => $request->status,
            'value' => 0,
            'next_action' => null,
            'created_at' => now(),
            'updated_at' => now()
        ]);

        $lead = DB::table('leads')->where('id', $leadId)->first();

        return response()->json([
            'success' => true,
            'message' => 'Lead créé avec succès',
            'data' => $lead
        ], 201);
    }

    // Mettre à jour un lead
    public function updateLead(Request $request, $id)
    {
        $user = $request->user();

        $validator = Validator::make($request->all(), [
            'name' => 'string|max:255',
            'email' => 'email|max:255',
            'phone' => 'nullable|string|max:50',
            'company' => 'nullable|string|max:255',
            'status' => 'string|in:Nouveau,Contacté,Négociation,Gagné,Perdu',
            'value' => 'numeric|min:0',
            'next_action' => 'nullable|string'
        ]);

        if ($validator->fails()) {
            return response()->json(['errors' => $validator->errors()], 422);
        }

        $lead = DB::table('leads')
            ->where('id', $id)
            ->where('user_id', $user->id)
            ->first();

        if (!$lead) {
            return response()->json(['error' => 'Lead non trouvé'], 404);
        }

        $updateData = [];
        if ($request->has('name')) $updateData['name'] = $request->name;
        if ($request->has('email')) $updateData['email'] = $request->email;
        if ($request->has('phone')) $updateData['phone'] = $request->phone;
        if ($request->has('company')) $updateData['company'] = $request->company;
        if ($request->has('status')) $updateData['status'] = $request->status;
        if ($request->has('value')) $updateData['value'] = $request->value;
        if ($request->has('next_action')) $updateData['next_action'] = $request->next_action;
        $updateData['updated_at'] = now();

        DB::table('leads')->where('id', $id)->update($updateData);

        $updatedLead = DB::table('leads')->where('id', $id)->first();

        return response()->json([
            'success' => true,
            'message' => 'Lead mis à jour avec succès',
            'data' => $updatedLead
        ]);
    }

    // Supprimer un lead
    public function deleteLead(Request $request, $id)
    {
        $user = $request->user();

        $deleted = DB::table('leads')
            ->where('id', $id)
            ->where('user_id', $user->id)
            ->delete();

        if (!$deleted) {
            return response()->json(['error' => 'Lead non trouvé'], 404);
        }

        return response()->json([
            'success' => true,
            'message' => 'Lead supprimé avec succès'
        ]);
    }

    // Créer la table leads si elle n'existe pas
    private function createLeadsTable()
    {
        Schema::create('leads', function ($table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->onDelete('cascade');
            $table->string('name');
            $table->string('email');
            $table->string('phone')->nullable();
            $table->string('company')->nullable();
            $table->string('status')->default('Nouveau');
            $table->decimal('value', 10, 2)->default(0);
            $table->string('next_action')->nullable();
            $table->timestamps();
        });
    }
}
