<?php

namespace App\Modules\DesignSystems\Controllers;

use App\Http\Controllers\Controller;
use App\Services\DesignSystemService;
use Illuminate\Http\Request;

class DesignSystemController extends Controller
{
    protected DesignSystemService $designSystemService;

    public function __construct(DesignSystemService $designSystemService)
    {
        $this->designSystemService = $designSystemService;
    }

    public function index(Request $request)
    {
        $tenant = $request->user()->tenant;
        $designSystems = $this->designSystemService->getDesignSystems($tenant, $request->all());
        return $this->success(['design_systems' => $designSystems]);
    }

    public function show(Request $request, int $id)
    {
        $tenant = $request->user()->tenant;
        $designSystem = $this->designSystemService->getDesignSystem($tenant, $id);
        return $this->success(['design_system' => $designSystem]);
    }

    public function generate(Request $request)
    {
        $validated = $request->validate([
            'prompt' => 'required|string',
            'name' => 'nullable|string|max:255',
            'description' => 'nullable|string',
            'language' => 'nullable|string',
        ]);

        $tenant = $request->user()->tenant;
        $result = $this->designSystemService->generateFromPrompt($tenant, $request->user(), $validated);
        return $this->success($result, 'Design system generation started', 202);
    }

    public function update(Request $request, int $id)
    {
        $tenant = $request->user()->tenant;
        $designSystem = $this->designSystemService->updateDesignSystem($tenant, $id, $request->all());
        return $this->success(['design_system' => $designSystem], 'Design system updated');
    }

    public function activate(Request $request, int $id)
    {
        $tenant = $request->user()->tenant;
        $this->designSystemService->activateDesignSystem($tenant, $id);
        return $this->success(null, 'Design system activated');
    }

    public function destroy(Request $request, int $id)
    {
        $tenant = $request->user()->tenant;
        $this->designSystemService->deleteDesignSystem($tenant, $id);
        return $this->success(null, 'Design system deleted');
    }
}