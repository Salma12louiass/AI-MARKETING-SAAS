import { defineStore } from 'pinia'
import { ref } from 'vue'
import billingService from '../services/billingService'

export const useCreditsStore = defineStore('credits', () => {
  const credits = ref(0)
  const subscription = ref(null)
  const isLoading = ref(false)

  const fetchCredits = async () => {
    isLoading.value = true
    try {
      const response = await billingService.getCredits()
      credits.value = response.credits || response.balance || 0
      return credits.value
    } catch (error) {
      console.error('Erreur chargement crédits:', error)
      // Valeur par défaut pour le développement
      credits.value = 145
      return credits.value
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
      return null
    }
  }

  return {
    credits,
    subscription,
    isLoading,
    fetchCredits,
    fetchSubscription
  }
})
