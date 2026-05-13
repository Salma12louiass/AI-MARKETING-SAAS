import api from './api'

export default {
  // Récupérer le profil
  async getProfile() {
    const response = await api.get('/auth/me')
    return response.data
  },

  // Mettre à jour le profil
  async updateProfile(data) {
    const response = await api.put('/auth/profile', {
      name: data.name,
      email: data.email,
      company: data.company,
      phone: data.phone
    })
    return response.data
  },

  // Changer le mot de passe
  async changePassword(data) {
    const response = await api.post('/auth/change-password', {
      current_password: data.current_password,
      password: data.password,
      password_confirmation: data.password_confirmation
    })
    return response.data
  },

  // Récupérer les statistiques utilisateur
  async getStats() {
    const response = await api.get('/auth/stats')
    return response.data
  },

  // Récupérer l'historique des activités
  async getActivities(page = 1) {
    const response = await api.get('/auth/activities', { params: { page } })
    return response.data
  }
}
