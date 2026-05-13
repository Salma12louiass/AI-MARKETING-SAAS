import api from './api'

export default {
  // Récupérer tous les design systems
  async getAll() {
    const response = await api.get('/design-systems')
    return response.data
  },

  // Récupérer un design system spécifique
  async getById(id) {
    const response = await api.get(`/design-systems/${id}`)
    return response.data
  },

  // Générer un nouveau design system
  async generate(data) {
    const response = await api.post('/design-systems/generate', {
      company_name: data.companyName,
      industry: data.industry,
      description: data.description,
      values: data.values
    })
    return response.data
  },

  // Mettre à jour un design system
  async update(id, data) {
    const response = await api.put(`/design-systems/${id}`, data)
    return response.data
  },

  // Activer un design system
  async activate(id) {
    const response = await api.post(`/design-systems/${id}/activate`)
    return response.data
  },

  // Supprimer un design system
  async delete(id) {
    const response = await api.delete(`/design-systems/${id}`)
    return response.data
  }
}
