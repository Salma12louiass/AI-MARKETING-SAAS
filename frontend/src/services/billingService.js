import api from './api'

export default {
  async getSubscription() {
    const response = await api.get('/billing/subscription')
    return response.data
  },

  async getCredits() {
    const response = await api.get('/billing/credits')
    return response.data
  },

  async getCreditPackages() {
    const response = await api.get('/billing/credit-packages')
    return response.data
  },

  async getTransactions() {
    const response = await api.get('/billing/transactions')
    return response.data
  },

  async getStats() {
    const response = await api.get('/billing/stats')
    return response.data
  },

  // Changer d'abonnement (sans Stripe)
  async changeSubscription(planId) {
    const response = await api.post('/billing/change-subscription', { plan_id: planId })
    return response.data
  },

  // Acheter des crédits (sans Stripe)
  async purchaseCredits(packageId) {
    const response = await api.post('/billing/purchase-credits', { package_id: packageId })
    return response.data
  },

  // Stripe - à utiliser plus tard
  async changeSubscriptionViaStripe(planId) {
    const response = await api.post('/stripe/create-subscription', { plan_id: planId })
    return response.data
  },

  async purchaseCreditsViaStripe(packageId) {
    const response = await api.post('/stripe/create-credit-purchase', { package_id: packageId })
    return response.data
  }
}
