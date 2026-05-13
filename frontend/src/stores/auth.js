import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../services/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token'))
  const isLoading = ref(false)
  const error = ref(null)
  const isInitialized = ref(false)

  const isAuthenticated = computed(() => !!token.value && !!user.value)

  // Retourne les vraies valeurs ou null
  const userName = computed(() => {
    if (!user.value) return null
    // Essaye différents champs possibles
    if (user.value.name) return user.value.name
    if (user.value.first_name) {
      const lastName = user.value.last_name ? ` ${user.value.last_name}` : ''
      return `${user.value.first_name}${lastName}`
    }
    return null
  })

  const userEmail = computed(() => user.value?.email || null)
  const userCompany = computed(() => user.value?.company || user.value?.tenant_name || null)

  const userInitials = computed(() => {
    const name = userName.value
    if (!name) return null
    const parts = name.split(' ')
    if (parts.length >= 2) {
      return (parts[0][0] + parts[1][0]).toUpperCase()
    }
    return name.substring(0, 2).toUpperCase()
  })

  const initAuth = () => {
    const storedUser = localStorage.getItem('user')
    const storedToken = localStorage.getItem('token')

    if (storedToken) {
      token.value = storedToken
    }
    if (storedUser) {
      try {
        const parsedUser = JSON.parse(storedUser)
        user.value = parsedUser
        console.log('[Auth] Utilisateur depuis localStorage:', parsedUser)
      } catch (e) {
        console.error('[Auth] Erreur parsing:', e)
        localStorage.removeItem('user')
      }
    }
    isInitialized.value = true
  }

  const checkAuth = async () => {
    if (!token.value) {
      isInitialized.value = true
      return false
    }

    try {
      console.log('[Auth] Vérification token...')
      const response = await api.get('/auth/me')
      console.log('[Auth] Réponse brute getMe:', JSON.stringify(response.data, null, 2))

      // Extrait l'utilisateur (adapté à votre structure)
      let userData = null
      if (response.data?.data?.user) {
        userData = response.data.data.user
      } else if (response.data?.user) {
        userData = response.data.user
      } else if (response.data) {
        userData = response.data
      }

      if (userData) {
        user.value = userData
        localStorage.setItem('user', JSON.stringify(userData))
        console.log('[Auth] Utilisateur mis à jour:', userData)
        console.log('[Auth] Nom:', userData.name || userData.first_name || 'NON TROUVÉ')
      } else {
        console.error('[Auth] Pas de données utilisateur dans la réponse')
      }

      return true
    } catch (error) {
      console.error('[Auth] Erreur vérification:', error)
      if (error.response?.status === 401) {
        logout()
      }
      return false
    } finally {
      isInitialized.value = true
    }
  }

  const login = async (credentials) => {
    isLoading.value = true
    error.value = null

    try {
      console.log('[Auth] Connexion:', credentials.email)
      const response = await api.post('/auth/login', {
        email: credentials.email,
        password: credentials.password
      })

      console.log('[Auth] Réponse login brute:', JSON.stringify(response.data, null, 2))

      const responseData = response.data
      let userData = null
      let tokenData = null

      // Extraction adaptée à votre structure
      if (responseData?.data?.user && responseData?.data?.token) {
        userData = responseData.data.user
        tokenData = responseData.data.token
      } else if (responseData?.user && responseData?.token) {
        userData = responseData.user
        tokenData = responseData.token
      } else if (responseData?.token) {
        tokenData = responseData.token
        userData = responseData.user || responseData.data?.user
      }

      if (tokenData && userData) {
        token.value = tokenData
        user.value = userData
        localStorage.setItem('token', tokenData)
        localStorage.setItem('user', JSON.stringify(userData))

        console.log('[Auth] Connexion réussie!')
        console.log('[Auth] Nom utilisateur:', userData.name || userData.first_name || 'NON DÉFINI')
        console.log('[Auth] Email:', userData.email)

        return { success: true, user: userData }
      } else {
        console.error('[Auth] Structure inattendue:', responseData)
        return { success: false, error: 'Structure de réponse invalide' }
      }
    } catch (err) {
      console.error('[Auth] Erreur:', err)
      return { success: false, error: err.response?.data?.message || 'Erreur de connexion' }
    } finally {
      isLoading.value = false
    }
  }

  const register = async (userData) => {
    isLoading.value = true
    error.value = null

    try {
      const response = await api.post('/auth/register', {
        name: userData.name,
        email: userData.email,
        password: userData.password,
        password_confirmation: userData.password_confirmation,
        company: userData.company,
        phone: userData.phone || null
      })

      const responseData = response.data
      let userResponse = responseData?.data?.user || responseData?.user
      let tokenResponse = responseData?.data?.token || responseData?.token

      if (tokenResponse && userResponse) {
        token.value = tokenResponse
        user.value = userResponse
        localStorage.setItem('token', tokenResponse)
        localStorage.setItem('user', JSON.stringify(userResponse))
        return { success: true, user: userResponse }
      } else {
        return { success: false, error: 'Réponse invalide' }
      }
    } catch (err) {
      console.error('[Auth] Erreur:', err)
      if (err.response?.data?.errors) {
        return { success: false, errors: err.response.data.errors }
      }
      return { success: false, error: err.response?.data?.message || "Erreur d'inscription" }
    } finally {
      isLoading.value = false
    }
  }

  const logout = async () => {
    try {
      if (token.value) {
        await api.post('/auth/logout')
      }
    } catch (error) {
      console.error(error)
    } finally {
      user.value = null
      token.value = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      console.log('[Auth] Déconnecté')
    }
  }

  return {
    user,
    token,
    isLoading,
    error,
    isAuthenticated,
    isInitialized,
    userName,
    userEmail,
    userCompany,
    userInitials,
    initAuth,
    checkAuth,
    login,
    register,
    logout,
  }
})
