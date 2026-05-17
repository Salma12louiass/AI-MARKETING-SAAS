<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-3xl font-bold text-white">💰 Facturation & Abonnements</h1>
      <p class="text-gray-400 mt-1">Gérez votre abonnement et vos paiements</p>
    </div>

    <div v-if="isLoading" class="flex justify-center py-12">
      <div class="w-12 h-12 border-4 border-primary-500 border-t-transparent rounded-full animate-spin"></div>
    </div>

    <div v-else>
      <!-- Current Plan -->
      <div class="gradient-bg rounded-2xl p-8 text-white relative overflow-hidden">
        <div class="relative z-10">
          <div class="flex justify-between items-start flex-wrap gap-4">
            <div>
              <h2 class="text-2xl font-bold mb-2">Plan {{ currentPlan?.name || 'Gratuit' }}</h2>
              <p class="text-white/80">{{ currentPlan?.description || 'Découvrez nos fonctionnalités' }}</p>
            </div>
            <button @click="openChangePlanModal" class="px-6 py-2 bg-white/20 backdrop-blur-sm text-white rounded-xl font-semibold hover:bg-white/30 transition-all duration-300">
              Changer de plan
            </button>
          </div>
          <div class="mt-6">
            <p class="text-4xl font-bold">{{ currentPlan?.price || '0' }} <span class="text-lg font-normal">/mois</span></p>
            <p class="text-white/70 text-sm mt-2">{{ currentPlan?.billing_period || 'Facturé mensuellement' }}</p>
          </div>
        </div>
        <!-- Effet de fond animé -->
        <div class="absolute top-0 right-0 w-64 h-64 bg-white/10 rounded-full blur-3xl -mr-32 -mt-32"></div>
        <div class="absolute bottom-0 left-0 w-48 h-48 bg-white/10 rounded-full blur-3xl -ml-24 -mb-24"></div>
      </div>

      <!-- Usage Stats -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div class="bg-dark-200 rounded-2xl p-6 shadow-sm border border-white/5">
          <div class="flex items-center justify-between mb-4">
            <div class="w-12 h-12 rounded-xl bg-primary-500/10 flex items-center justify-center">
              <span class="text-2xl">⚡</span>
            </div>
            <span class="text-sm text-gray-500">Ce mois</span>
          </div>
          <h3 class="text-gray-400 text-sm">Crédits utilisés</h3>
          <p class="text-2xl font-bold text-white mt-1">{{ creditsUsed }} / {{ planCredits }}</p>
          <div class="mt-3 w-full bg-dark-300 rounded-full h-2">
            <div class="gradient-bg h-2 rounded-full transition-all duration-500" :style="{ width: creditPercentage + '%' }"></div>
          </div>
          <p class="text-xs text-gray-500 mt-2">Renouvellement le {{ renewalDate }}</p>
        </div>

        <div class="bg-dark-200 rounded-2xl p-6 shadow-sm border border-white/5">
          <div class="flex items-center justify-between mb-4">
            <div class="w-12 h-12 rounded-xl bg-secondary-500/10 flex items-center justify-center">
              <span class="text-2xl">📊</span>
            </div>
          </div>
          <h3 class="text-gray-400 text-sm">Générations IA</h3>
          <p class="text-2xl font-bold text-white mt-1">{{ totalGenerations }}</p>
          <p class="text-xs text-green-400 mt-2">↑ +{{ generationGrowth }}% vs mois dernier</p>
        </div>

        <div class="bg-dark-200 rounded-2xl p-6 shadow-sm border border-white/5">
          <div class="flex items-center justify-between mb-4">
            <div class="w-12 h-12 rounded-xl bg-emerald-500/10 flex items-center justify-center">
              <span class="text-2xl">💰</span>
            </div>
          </div>
          <h3 class="text-gray-400 text-sm">Total dépensé</h3>
          <p class="text-2xl font-bold text-white mt-1">{{ totalSpent }} €</p>
          <button @click="openBuyCreditsModal" class="mt-3 text-sm text-primary-400 hover:text-primary-300 transition">
            + Acheter des crédits
          </button>
        </div>
      </div>

      <!-- Historique factures -->
      <div class="bg-dark-200 rounded-2xl shadow-sm overflow-hidden border border-white/5">
        <div class="p-6 border-b border-white/10">
          <h2 class="text-xl font-semibold text-white">📄 Historique des transactions</h2>
        </div>
        <div v-if="transactions.length === 0" class="p-12 text-center">
          <div class="text-5xl mb-3">📭</div>
          <p class="text-gray-400">Aucune transaction pour le moment</p>
          <p class="text-xs text-gray-500 mt-1">Vos achats apparaîtront ici</p>
        </div>
        <div v-else class="divide-y divide-white/5">
          <div v-for="transaction in transactions" :key="transaction.id" class="flex items-center justify-between p-5 hover:bg-white/5 transition-all duration-300">
            <div>
              <p class="font-medium text-white">{{ formatDate(transaction.created_at) }}</p>
              <p class="text-sm text-gray-400">{{ transaction.description }}</p>
            </div>
            <div class="text-right">
              <p class="font-bold text-green-400">{{ transaction.amount }} €</p>
              <span class="inline-flex px-2 py-1 text-xs rounded-full" :class="transaction.status === 'completed' ? 'bg-green-500/20 text-green-400' : 'bg-yellow-500/20 text-yellow-400'">
                {{ transaction.status === 'completed' ? '✓ Terminé' : 'En attente' }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal Changer de plan -->
    <div v-if="showChangePlanModal" class="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50">
      <div class="bg-dark-200 rounded-2xl p-6 max-w-2xl w-full mx-4 max-h-[80vh] overflow-y-auto border border-white/10">
        <div class="flex justify-between items-center mb-4 pb-4 border-b border-white/10">
          <h2 class="text-2xl font-bold text-white">Choisissez votre plan</h2>
          <button @click="showChangePlanModal = false" class="text-gray-400 hover:text-white text-2xl transition">✕</button>
        </div>

        <div class="grid md:grid-cols-2 gap-4">
          <div
            v-for="plan in plans"
            :key="plan.id"
            class="p-6 border-2 rounded-xl cursor-pointer transition-all duration-300 hover:shadow-lg"
            :class="selectedPlan?.id === plan.id ? 'border-primary-500 bg-primary-500/10' : 'border-white/10 bg-white/5'"
            @click="selectedPlan = plan"
          >
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-white">{{ plan.name }}</h3>
                <p class="text-3xl font-bold text-white mt-2">{{ plan.price }}<span class="text-base font-normal text-gray-400">€/mois</span></p>
              </div>
              <span v-if="plan.popular" class="px-2 py-1 bg-primary-500/20 text-primary-400 text-xs rounded-full">Populaire</span>
            </div>
            <ul class="mt-4 space-y-2">
              <li v-for="feature in plan.features" :key="feature" class="text-sm text-gray-300 flex items-center">
                <span class="text-green-400 mr-2">✓</span> {{ feature }}
              </li>
            </ul>
          </div>
        </div>

        <div class="mt-6 pt-4 border-t border-white/10 flex space-x-3">
          <button
            @click="confirmChangePlan"
            :disabled="!selectedPlan || isLoadingPayment"
            class="flex-1 py-3 gradient-bg text-white rounded-xl font-semibold disabled:opacity-50 transition-all duration-300 hover:shadow-lg"
          >
            <span v-if="isLoadingPayment" class="inline-flex items-center justify-center">
              <span class="animate-spin mr-2">⏳</span>
              Redirection...
            </span>
            <span v-else>Continuer vers paiement</span>
          </button>
          <button @click="showChangePlanModal = false" class="flex-1 py-3 border border-white/20 rounded-xl text-white font-semibold hover:bg-white/10 transition-all duration-300">
            Annuler
          </button>
        </div>

        <p class="text-xs text-gray-500 text-center mt-4">
          🔒 Paiement sécurisé par Stripe. Vous serez redirigé vers la page de paiement.
        </p>
      </div>
    </div>

    <!-- Modal Acheter des crédits -->
    <div v-if="showBuyCreditsModal" class="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50">
      <div class="bg-dark-200 rounded-2xl p-6 max-w-md w-full mx-4 border border-white/10">
        <div class="flex justify-between items-center mb-4 pb-4 border-b border-white/10">
          <h2 class="text-2xl font-bold text-white">Acheter des crédits</h2>
          <button @click="showBuyCreditsModal = false" class="text-gray-400 hover:text-white text-2xl transition">✕</button>
        </div>

        <div class="space-y-3">
          <div
            v-for="pack in creditPackages"
            :key="pack.id"
            class="p-4 border-2 rounded-xl cursor-pointer transition-all duration-300 hover:shadow-lg"
            :class="selectedPackage?.id === pack.id ? 'border-primary-500 bg-primary-500/10' : 'border-white/10 bg-white/5'"
            @click="selectedPackage = pack"
          >
            <div class="flex justify-between items-center">
              <div>
                <p class="text-2xl font-bold text-white">{{ pack.credits }}</p>
                <p class="text-sm text-gray-400">crédits</p>
              </div>
              <div class="text-right">
                <p class="text-2xl font-bold text-primary-400">{{ pack.price }} €</p>
                <p v-if="pack.popular" class="text-xs text-primary-400">Populaire</p>
              </div>
            </div>
            <p class="text-xs text-gray-500 mt-2">Soit {{ (pack.price / pack.credits * 100).toFixed(2) }} centimes par crédit</p>
          </div>
        </div>

        <div class="mt-6 pt-4 border-t border-white/10 flex space-x-3">
          <button
            @click="confirmPurchaseCredits"
            :disabled="!selectedPackage || isLoadingPayment"
            class="flex-1 py-3 gradient-bg text-white rounded-xl font-semibold disabled:opacity-50 transition-all duration-300 hover:shadow-lg"
          >
            <span v-if="isLoadingPayment" class="inline-flex items-center justify-center">
              <span class="animate-spin mr-2">⏳</span>
              Redirection...
            </span>
            <span v-else>Acheter {{ selectedPackage?.credits || 0 }} crédits</span>
          </button>
          <button @click="showBuyCreditsModal = false" class="flex-1 py-3 border border-white/20 rounded-xl text-white font-semibold hover:bg-white/10 transition-all duration-300">
            Annuler
          </button>
        </div>

        <p class="text-xs text-gray-500 text-center mt-4">
          🔒 Paiement sécurisé par Stripe (CB, Visa, Mastercard)
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useCreditsStore } from '../stores/credits'
import billingService from '../services/billingService'

const creditsStore = useCreditsStore()

const isLoading = ref(true)
const isLoadingPayment = ref(false)
const showChangePlanModal = ref(false)
const showBuyCreditsModal = ref(false)
const selectedPlan = ref(null)
const selectedPackage = ref(null)

const currentPlan = ref(null)
const creditPackages = ref([])
const transactions = ref([])
const creditsUsed = ref(0)
const totalGenerations = ref(0)
const generationGrowth = ref(0)
const totalSpent = ref(0)
const planCredits = ref(500)

const plans = ref([
  { id: 1, name: 'Starter', price: 19, credits: 100, features: ['100 crédits/mois', 'Images HD', 'Support email', 'Jusqu\'à 3 utilisateurs'], popular: false },
  { id: 2, name: 'Professional', price: 49, credits: 500, features: ['500 crédits/mois', 'Images Ultra HD', 'Vidéo 4K', 'Support prioritaire', 'Jusqu\'à 10 utilisateurs', 'API access'], popular: true },
  { id: 3, name: 'Enterprise', price: 149, credits: 2000, features: ['2000 crédits/mois', 'Toutes fonctionnalités', 'Support dédié', 'Utilisateurs illimités', 'API illimitée', 'SLA garanti'], popular: false }
])

const creditPercentage = computed(() => {
  if (planCredits.value === 0) return 0
  return (creditsUsed.value / planCredits.value) * 100
})

const renewalDate = computed(() => {
  const date = new Date()
  date.setDate(1)
  date.setMonth(date.getMonth() + 1)
  return date.toLocaleDateString('fr-FR')
})

const formatDate = (date) => {
  return new Date(date).toLocaleDateString('fr-FR', { year: 'numeric', month: 'long', day: 'numeric' })
}

const loadBillingData = async () => {
  isLoading.value = true
  try {
    const subscription = await billingService.getSubscription()
    currentPlan.value = subscription.plan || { id: 0, name: 'Gratuit', price: 0 }
    planCredits.value = currentPlan.value?.credits || 100

    const packages = await billingService.getCreditPackages()
    creditPackages.value = packages.packages || [
      { id: 1, credits: 100, price: 9, popular: false },
      { id: 2, credits: 500, price: 39, popular: true },
      { id: 3, credits: 1000, price: 69, popular: false }
    ]

    const transactionsData = await billingService.getTransactions()
    transactions.value = transactionsData.transactions || []

    const stats = await billingService.getStats()
    creditsUsed.value = stats.credits_used || 0
    totalGenerations.value = stats.total_generations || 0
    generationGrowth.value = stats.growth || 0
    totalSpent.value = stats.total_spent || 0

  } catch (error) {
    console.error('Erreur chargement:', error)
  } finally {
    isLoading.value = false
  }
}

const openChangePlanModal = () => {
  selectedPlan.value = currentPlan.value
  showChangePlanModal.value = true
}

const openBuyCreditsModal = () => {
  selectedPackage.value = null
  showBuyCreditsModal.value = true
}

const confirmChangePlan = async () => {
  if (!selectedPlan.value) return

  isLoadingPayment.value = true
  try {
    const result = await billingService.changeSubscription(selectedPlan.value.id)
    if (result.success) {
      alert(`✅ ${result.message}`)
      showChangePlanModal.value = false
      await loadBillingData()
      await creditsStore.fetchCredits()
    }
  } catch (error) {
    console.error('Erreur:', error)
    alert('Erreur lors du changement de plan')
  } finally {
    isLoadingPayment.value = false
  }
}

const confirmPurchaseCredits = async () => {
  if (!selectedPackage.value) return

  isLoadingPayment.value = true
  try {
    const result = await billingService.purchaseCredits(selectedPackage.value.id)
    if (result.success) {
      alert(`✅ ${result.message}`)
      showBuyCreditsModal.value = false
      await loadBillingData()
      await creditsStore.fetchCredits()
    }
  } catch (error) {
    console.error('Erreur:', error)
    alert('Erreur lors de l\'achat')
  } finally {
    isLoadingPayment.value = false
  }
}

// Vérifier le retour de Stripe
const checkStripeReturn = () => {
  const urlParams = new URLSearchParams(window.location.search)
  const sessionId = urlParams.get('session_id')
  const canceled = urlParams.get('canceled')

  if (canceled) {
    alert('Paiement annulé')
  } else if (sessionId) {
    alert('✅ Paiement réussi ! Vos crédits ont été ajoutés')
    loadBillingData()
    creditsStore.fetchCredits()
    // Nettoyer l'URL
    window.history.replaceState({}, document.title, window.location.pathname)
  }
}

onMounted(() => {
  loadBillingData()
  checkStripeReturn()
})
</script>

<style scoped>
/* Couleurs de base du thème sombre */
.bg-dark-200 {
  background-color: #1a1a2e;
}

.bg-dark-300 {
  background-color: #2a2a3a;
}

.border-white\/5 {
  border-color: rgba(255, 255, 255, 0.05);
}

.border-white\/10 {
  border-color: rgba(255, 255, 255, 0.1);
}

.border-white\/20 {
  border-color: rgba(255, 255, 255, 0.2);
}

/* Gradient background */
.gradient-bg {
  background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
}

/* Animation pour le spinner */
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.animate-spin {
  animation: spin 1s linear infinite;
}

/* Transition hover */
.transition-all {
  transition-property: all;
  transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
  transition-duration: 300ms;
}

/* Backdrop blur */
.backdrop-blur-sm {
  backdrop-filter: blur(4px);
}
</style>
