<?php

namespace App\Services;

use App\Models\Tenant;
use App\Models\Subscription;
use Illuminate\Support\Facades\Log;
use Stripe\StripeClient;

class PaymentService
{
    protected StripeClient $stripe;

    public function __construct()
    {
        $this->stripe = new StripeClient(config('services.stripe.secret'));
    }

    public function createStripeCustomer(Tenant $tenant): string
    {
        $customer = $this->stripe->customers->create([
            'name' => $tenant->name,
            'email' => $tenant->users()->first()?->email,
            'metadata' => ['tenant_id' => $tenant->id],
        ]);

        $tenant->update(['stripe_customer_id' => $customer->id]);
        return $customer->id;
    }

    public function createSubscription(Tenant $tenant, string $priceId, string $paymentMethodId): Subscription
    {
        if (!$tenant->stripe_customer_id) {
            $this->createStripeCustomer($tenant);
        }

        $this->stripe->paymentMethods->retrieve($paymentMethodId)->attach([
            'customer' => $tenant->stripe_customer_id,
        ]);

        $stripeSubscription = $this->stripe->subscriptions->create([
            'customer' => $tenant->stripe_customer_id,
            'items' => [['price' => $priceId]],
            'default_payment_method' => $paymentMethodId,
            'expand' => ['latest_invoice.payment_intent'],
        ]);

        return Subscription::create([
            'tenant_id' => $tenant->id,
            'stripe_subscription_id' => $stripeSubscription->id,
            'stripe_price_id' => $priceId,
            'stripe_customer_id' => $tenant->stripe_customer_id,
            'status' => $stripeSubscription->status,
            'plan_type' => $this->getPlanTypeFromPrice($priceId),
            'credits_per_month' => $this->getCreditsFromPrice($priceId),
            'amount' => $stripeSubscription->items->data[0]->price->unit_amount / 100,
            'currency' => $stripeSubscription->currency,
            'starts_at' => now(),
            'ends_at' => $stripeSubscription->current_period_end ? \Carbon\Carbon::parse($stripeSubscription->current_period_end) : null,
        ]);
    }

    public function cancelSubscription(Tenant $tenant, bool $atPeriodEnd = true): Subscription
    {
        $subscription = $tenant->subscription;

        $this->stripe->subscriptions->update(
            $subscription->stripe_subscription_id,
            ['cancel_at_period_end' => $atPeriodEnd]
        );

        $subscription->update(['cancel_at_period_end' => $atPeriodEnd]);
        return $subscription->fresh();
    }

    protected function getPlanTypeFromPrice(string $priceId): string
    {
        return config('services.stripe.plans.' . $priceId . '.type', 'basic');
    }

    protected function getCreditsFromPrice(string $priceId): int
    {
        return config('services.stripe.plans.' . $priceId . '.credits', 100);
    }

    public function handleStripeWebhook(array $payload): void
    {
        $eventType = $payload['type'];

        switch ($eventType) {
            case 'invoice.payment_succeeded':
                $this->handleInvoicePaymentSucceeded($payload['data']['object']);
                break;
            case 'customer.subscription.deleted':
                $this->handleSubscriptionDeleted($payload['data']['object']);
                break;
        }
    }

    protected function handleInvoicePaymentSucceeded(array $invoice): void
    {
        $subscription = Subscription::where('stripe_subscription_id', $invoice['subscription'])->first();
        if ($subscription) {
            app(CreditService::class)->addCreditsToTenant(
                $subscription->tenant,
                $subscription->credits_per_month,
                "Monthly subscription credits - {$invoice['number']}"
            );
        }
    }

    protected function handleSubscriptionDeleted(array $stripeSubscription): void
    {
        Subscription::where('stripe_subscription_id', $stripeSubscription['id'])->update(['status' => 'canceled']);
    }
}