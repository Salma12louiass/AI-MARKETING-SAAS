<?php

use Illuminate\Support\Facades\Route;
use App\Modules\Auth\Controllers\AuthController;
use App\Modules\Billing\Controllers\BillingController;
use App\Modules\AI\Controllers\AIController;
use App\Modules\AI\Controllers\VoiceController;
use App\Modules\DesignSystems\Controllers\DesignSystemController;
use App\Modules\CRM\Controllers\CRMController;
use App\Modules\Dashboard\Controllers\DashboardController;
use App\Modules\AI\Controllers\VideoController;

// ==================== AUTH ====================
Route::post('/auth/register', [AuthController::class, 'register']);
Route::post('/auth/login', [AuthController::class, 'login']);
Route::get('/video/status/{id}', [VideoController::class, 'getStatus']);
Route::post('/video/webhook', [VideoController::class, 'webhook']);

// ==================== AUTHENTIFIEES ====================
Route::middleware('auth:sanctum')->group(function () {

    // Auth
    Route::post('/auth/logout', [AuthController::class, 'logout']);
    Route::get('/auth/me', [AuthController::class, 'me']);

    // Billing
    Route::get('/billing/subscription', [BillingController::class, 'getSubscription']);
    Route::get('/billing/credits', [BillingController::class, 'getCredits']);
    Route::get('/billing/credit-packages', [BillingController::class, 'getCreditPackages']);
    Route::get('/billing/transactions', [BillingController::class, 'getTransactions']);
    Route::get('/billing/stats', [BillingController::class, 'getStats']);
    Route::post('/billing/change-subscription', [BillingController::class, 'changeSubscription']);
    Route::post('/billing/purchase-credits', [BillingController::class, 'purchaseCredits']);

    // ==================== VOICE SERVICES ====================
    Route::prefix('voice')->group(function () {
        Route::get('/voices', [VoiceController::class, 'getVoices']);
        Route::post('/generate', [VoiceController::class, 'generate']);
        Route::post('/transcribe', [VoiceController::class, 'transcribe']);
        Route::post('/clone', [VoiceController::class, 'cloneVoice']);
        Route::get('/cloned', [VoiceController::class, 'getClonedVoices']);
        Route::delete('/cloned/{id}', [VoiceController::class, 'deleteClonedVoice']);
        Route::post('/clean', [VoiceController::class, 'cleanAudio']);
        Route::get('/history', [VoiceController::class, 'getHistory']);
        Route::delete('/history/{id}', [VoiceController::class, 'deleteGeneration']);
    });
    // ==================== video ====================
    Route::prefix('video')->group(function () {
        Route::get('/models', [VideoController::class, 'getModels']);
        Route::post('/generate', [VideoController::class, 'generate']);
        Route::get('/status/{id}', [VideoController::class, 'getStatus']);
        Route::get('/history', [VideoController::class, 'getHistory']);
        Route::delete('/{id}', [VideoController::class, 'deleteVideo']);
    });


    // ==================== AI SERVICES ====================
    // AI SERVICES
    Route::prefix('ai')->group(function () {
        // Image
        Route::post('/generate/image', [AIController::class, 'generateImage']);
        Route::get('/image/history', [AIController::class, 'getImageHistory']);
        Route::delete('/image/{id}', [AIController::class, 'deleteImage']);
    });

    // Design Systems
    Route::get('/design-systems', [DesignSystemController::class, 'index']);
    Route::get('/design-systems/{id}', [DesignSystemController::class, 'show']);
    Route::post('/design-systems/generate', [DesignSystemController::class, 'generate']);
    Route::put('/design-systems/{id}', [DesignSystemController::class, 'update']);
    Route::post('/design-systems/{id}/activate', [DesignSystemController::class, 'activate']);
    Route::delete('/design-systems/{id}', [DesignSystemController::class, 'destroy']);

    // CRM
    Route::get('/crm/leads', [CRMController::class, 'getLeads']);
    Route::post('/crm/leads', [CRMController::class, 'createLead']);
    Route::put('/crm/leads/{id}', [CRMController::class, 'updateLead']);
    Route::delete('/crm/leads/{id}', [CRMController::class, 'deleteLead']);
    //images

    // Dashboard routes
    Route::prefix('dashboard')->group(function () {
    Route::get('/stats', [DashboardController::class, 'getStats']);
    Route::get('/usage-chart', [DashboardController::class, 'getUsageChart']);
    Route::get('/generation-types', [DashboardController::class, 'getGenerationTypes']);
    Route::get('/activities', [DashboardController::class, 'getActivities']);
    Route::get('/activities/{id}', [DashboardController::class, 'getActivityDetails']);
    Route::delete('/activities/{id}', [DashboardController::class, 'deleteActivity']);
    Route::get('/monthly-stats', [DashboardController::class, 'getMonthlyStats']);
});

});
