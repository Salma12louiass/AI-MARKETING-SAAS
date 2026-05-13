import api from './api'

export default {
  async register(userData) {
    const response = await api.post('/auth/register', {
      name: userData.name,
      email: userData.email,
      password: userData.password,
      password_confirmation: userData.password_confirmation,
      company: userData.company,
      phone: userData.phone || null
    })
    console.log('[AuthService] Register response:', response.data)
    return response.data
  },

  async login(credentials) {
    const response = await api.post('/auth/login', {
      email: credentials.email,
      password: credentials.password
    })
    console.log('[AuthService] Login response:', response.data)
    console.log('[AuthService] Status:', response.status)
    return response.data
  },

  async getMe() {
    const response = await api.get('/auth/me')
    console.log('[AuthService] GetMe response:', response.data)
    return response.data
  },

  async logout() {
    const response = await api.post('/auth/logout')
    console.log('[AuthService] Logout response:', response.data)
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    return response.data
  }
}
