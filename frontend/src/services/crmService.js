import api from './api'

export default {
  async getLeads() {
    const response = await api.get('/crm/leads')
    return response.data
  },

  async createLead(data) {
    const response = await api.post('/crm/leads', data)
    return response.data
  },

  async updateLead(id, data) {
    const response = await api.put(`/crm/leads/${id}`, data)
    return response.data
  },

  async deleteLead(id) {
    const response = await api.delete(`/crm/leads/${id}`)
    return response.data
  }
}
