import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import billingService from '../services/billingService'

export const useCreditsStore = defineStore('credits', () => {
  const credits = ref(0)
  const subscription = ref(null)
  const isLoading = ref(false)

  // Calcul du nombre maximum de crédits selon l'abonnement
  const maxCredits = computed(() => {
    if (subscription.value?.plan?.credits) {
      return subscription.value.plan.credits
    }
    // Plans par défaut
    const plans = {
      1: 100,  // Starter
      2: 500,  // Professional
      3: 2000, // Enterprise
    }
    const planId = subscription.value?.plan?.id || 2
    return plans[planId] || 500
  })

  // Pourcentage de crédits restants
  const creditPercentage = computed(() => {
    if (maxCredits.value === 0) return 0
    const percentage = (credits.value / maxCredits.value) * 100
    return Math.min(percentage, 100)
  })

  // Classe CSS pour la barre de progression selon le niveau
  const creditBarClass = computed(() => {
    if (creditPercentage.value >= 80) return 'bg-red-500'
    if (creditPercentage.value >= 50) return 'bg-yellow-500'
    return 'bg-green-500'
  })

  const fetchCredits = async () => {
    isLoading.value = true
    try {
      const response = await billingService.getCredits()
      credits.value = response.credits || response.balance || 0
      return credits.value
    } catch (error) {
      console.error('Erreur chargement crédits:', error)
      credits.value = 0
      return 0
    } finally {
      isLoading.value = false
    }
  }

  const fetchSubscription = async () => {
    try {
      const response = await billingService.getSubscription()
      subscription.value = response
      return subscription.value
    } catch (error) {
      console.error('Erreur chargement abonnement:', error)
      subscription.value = { plan: { id: 2, name: 'Professional', credits: 500, price: 49 } }
      return subscription.value
    }
  }

  return {
    credits,
    subscription,
    isLoading,
    maxCredits,
    creditPercentage,
    creditBarClass,
    fetchCredits,
    fetchSubscription
  }
})
