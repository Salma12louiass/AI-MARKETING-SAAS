import api from './api'

export default {
  // Récupérer les statistiques du dashboard
  async getStats() {
    const response = await api.get('/dashboard/stats')
    return response.data
  },

  // Récupérer les données du graphique d'utilisation
  async getUsageChart(days = 7) {
    const response = await api.get('/dashboard/usage-chart', { params: { days } })
    return response.data
  },

  // Récupérer les activités récentes
  async getRecentActivities(limit = 5) {
    const response = await api.get('/dashboard/recent-activities', { params: { limit } })
    return response.data
  },

  // Récupérer les performances des campagnes
  async getCampaignPerformance() {
    const response = await api.get('/dashboard/campaign-performance')
    return response.data
  }
}
