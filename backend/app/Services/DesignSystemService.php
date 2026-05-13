<?php

namespace App\Services;

use App\Models\Tenant;
use App\Models\User;
use App\Models\DesignSystem;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;

class DesignSystemService
{
    protected CreditService $creditService;
    protected string $promptGenUrl;

    public function __construct(CreditService $creditService)
    {
        $this->creditService = $creditService;
        $this->promptGenUrl = config('services.ai.prompt_gen_url', 'http://localhost:8005');
    }

    protected function getCredits(): int
    {
        return config('services.ai.credits.design_system', 50);
    }

    public function generateFromPrompt(Tenant $tenant, User $user, array $data): array
    {
        $creditsRequired = $this->getCredits();

        if (!$this->creditService->hasCredits($user, $creditsRequired)) {
            throw new \Exception('Insufficient credits');
        }

        $designSystem = DesignSystem::create([
            'tenant_id' => $tenant->id,
            'user_id' => $user->id,
            'name' => $data['name'] ?? 'Generated Design System',
            'description' => $data['description'] ?? null,
            'generated_from_prompt' => $data['prompt'],
            'is_active' => true,
        ]);

        // Appel au service prompt-gen
        try {
            $response = Http::timeout(60)->post("{$this->promptGenUrl}/api/v1/generate/design-system", [
                'prompt' => $data['prompt'],
                'language' => $data['language'] ?? 'en',
            ]);

            if ($response->successful()) {
                $result = $response->json();

                $designSystem->update([
                    'brand_name' => $result['brand_name'] ?? null,
                    'industry' => $result['industry'] ?? null,
                    'target_audience' => $result['target_audience'] ?? null,
                    'brand_values' => $result['brand_values'] ?? [],
                    'brand_personality' => $result['brand_personality'] ?? [],
                    'color_palette' => $result['color_palette'] ?? [],
                    'typography' => $result['typography'] ?? [],
                    'voice_guidelines' => $result['voice_guidelines'] ?? null,
                    'tone_guidelines' => $result['tone_guidelines'] ?? null,
                    'visual_style' => $result['visual_style'] ?? [],
                ]);

                $this->creditService->deductCredits($user, $creditsRequired, "Design system generation", [
                    'source_type' => 'design_system_generation',
                    'source_id' => $designSystem->id,
                ]);

                return ['design_system' => $designSystem, 'generated' => true];
            }

            throw new \Exception("Prompt-gen error: {$response->status()}");
        } catch (\Exception $e) {
            Log::error("Design system generation failed: {$e->getMessage()}");
            throw $e;
        }
    }

    public function getDesignSystems(Tenant $tenant, array $filters = [])
    {
        $query = DesignSystem::where('tenant_id', $tenant->id);
        if (isset($filters['is_active'])) {
            $query->where('is_active', $filters['is_active']);
        }
        return $query->latest()->get();
    }

    public function getDesignSystem(Tenant $tenant, int $id): DesignSystem
    {
        return DesignSystem::where('tenant_id', $tenant->id)->where('id', $id)->firstOrFail();
    }

    public function updateDesignSystem(Tenant $tenant, int $id, array $data): DesignSystem
    {
        $designSystem = $this->getDesignSystem($tenant, $id);
        $designSystem->update($data);
        return $designSystem->fresh();
    }

    public function activateDesignSystem(Tenant $tenant, int $id): void
    {
        DesignSystem::where('tenant_id', $tenant->id)->where('id', '!=', $id)->update(['is_active' => false]);
        $this->getDesignSystem($tenant, $id)->activate();
    }

    public function deleteDesignSystem(Tenant $tenant, int $id): void
    {
        $this->getDesignSystem($tenant, $id)->delete();
    }
}