<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-3xl font-bold">👤 Mon profil</h1>
      <p class="text-gray-600 mt-1">Gérez vos informations personnelles</p>
    </div>

    <div v-if="isLoading" class="flex justify-center py-12">
      <div class="w-12 h-12 border-4 border-primary-600 border-t-transparent rounded-full animate-spin"></div>
    </div>

    <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Sidebar profil -->
      <div class="lg:col-span-1">
        <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 text-center sticky top-24">
          <div class="relative inline-block">
            <div class="w-32 h-32 gradient-bg rounded-full mx-auto flex items-center justify-center text-5xl text-white font-bold mb-4">
              {{ userInitials }}
            </div>
            <button @click="uploadAvatar" class="absolute bottom-0 right-0 bg-primary-600 text-white p-2 rounded-full hover:bg-primary-700 transition">
              📷
            </button>
          </div>
          <h2 class="text-xl font-semibold mt-2">{{ profile.name }}</h2>
          <p class="text-gray-500">{{ profile.email }}</p>
          <p v-if="profile.company" class="text-sm text-gray-500 mt-1">{{ profile.company }}</p>

          <div class="mt-4 pt-4 border-t border-gray-200 dark:border-dark-300">
            <div class="flex justify-between text-sm mb-2">
              <span class="text-gray-500">Membre depuis</span>
              <span class="font-medium">{{ memberSince }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-gray-500">Rôle</span>
              <span class="font-medium text-primary-600">{{ userRole }}</span>
            </div>
            <div class="flex justify-between text-sm mt-2">
              <span class="text-gray-500">Crédits restants</span>
              <span class="font-bold text-primary-600">{{ creditsStore.credits }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Form profil -->
      <div class="lg:col-span-2 space-y-6">
        <!-- Message de succès/erreur -->
        <div v-if="message.text" :class="message.type === 'success' ? 'bg-green-50 text-green-600 border-green-200' : 'bg-red-50 text-red-600 border-red-200'" class="border rounded-lg px-4 py-3">
          {{ message.text }}
        </div>

        <!-- Informations personnelles -->
        <div class="bg-white dark:bg-dark-200 rounded-2xl p-6">
          <h2 class="text-xl font-semibold mb-6">Informations du compte</h2>
          <form @submit.prevent="saveProfile" class="space-y-4">
            <div class="grid md:grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium mb-2">Nom complet</label>
                <input
                  v-model="profile.name"
                  type="text"
                  required
                  class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 focus:ring-2 focus:ring-primary-500"
                >
              </div>
              <div>
                <label class="block text-sm font-medium mb-2">Email</label>
                <input
                  v-model="profile.email"
                  type="email"
                  required
                  class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 focus:ring-2 focus:ring-primary-500"
                >
              </div>
              <div>
                <label class="block text-sm font-medium mb-2">Entreprise</label>
                <input
                  v-model="profile.company"
                  type="text"
                  class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 focus:ring-2 focus:ring-primary-500"
                >
              </div>
              <div>
                <label class="block text-sm font-medium mb-2">Téléphone</label>
                <input
                  v-model="profile.phone"
                  type="tel"
                  class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 focus:ring-2 focus:ring-primary-500"
                >
              </div>
            </div>

            <div class="flex space-x-3 pt-4">
              <button type="submit" :disabled="isSaving" class="px-6 py-2 gradient-bg text-white rounded-lg hover:shadow-lg transition disabled:opacity-50">
                {{ isSaving ? 'Sauvegarde...' : 'Sauvegarder' }}
              </button>
              <button type="button" @click="resetForm" class="px-6 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition">
                Annuler
              </button>
            </div>
          </form>
        </div>

        <!-- Changement mot de passe -->
        <div class="bg-white dark:bg-dark-200 rounded-2xl p-6">
          <h2 class="text-xl font-semibold mb-6">Changer le mot de passe</h2>
          <form @submit.prevent="changePassword" class="space-y-4">
            <div>
              <label class="block text-sm font-medium mb-2">Mot de passe actuel</label>
              <input
                v-model="passwordForm.current_password"
                type="password"
                required
                class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 focus:ring-2 focus:ring-primary-500"
              >
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">Nouveau mot de passe</label>
              <input
                v-model="passwordForm.password"
                type="password"
                required
                class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 focus:ring-2 focus:ring-primary-500"
              >
              <p class="text-xs text-gray-500 mt-1">Minimum 8 caractères, une majuscule et un chiffre</p>
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">Confirmer le mot de passe</label>
              <input
                v-model="passwordForm.password_confirmation"
                type="password"
                required
                class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 focus:ring-2 focus:ring-primary-500"
              >
            </div>
            <button type="submit" :disabled="isChangingPassword" class="px-6 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition disabled:opacity-50">
              {{ isChangingPassword ? 'Changement...' : 'Changer le mot de passe' }}
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useCreditsStore } from '../stores/credits'
import userService from '../services/userService'

const authStore = useAuthStore()
const creditsStore = useCreditsStore()

const isLoading = ref(true)
const isSaving = ref(false)
const isChangingPassword = ref(false)
const message = ref({ type: '', text: '' })

const profile = ref({
  name: '',
  email: '',
  company: '',
  phone: ''
})

const passwordForm = ref({
  current_password: '',
  password: '',
  password_confirmation: ''
})

const userInitials = computed(() => {
  const name = profile.value.name
  if (name) {
    const parts = name.split(' ')
    if (parts.length >= 2) {
      return (parts[0][0] + parts[1][0]).toUpperCase()
    }
    return name.substring(0, 2).toUpperCase()
  }
  return '?'
})

const memberSince = computed(() => {
  if (authStore.user?.created_at) {
    return new Date(authStore.user.created_at).toLocaleDateString('fr-FR', { month: 'long', year: 'numeric' })
  }
  return 'Nouveau membre'
})

const userRole = computed(() => {
  const role = authStore.user?.role || 'user'
  const roles = { admin: 'Administrateur', user: 'Utilisateur', premium: 'Premium' }
  return roles[role] || role
})

const loadProfile = async () => {
  isLoading.value = true
  try {
    const response = await userService.getProfile()
    const userData = response.data?.user || response.user || response
    profile.value = {
      name: userData.name || '',
      email: userData.email || '',
      company: userData.company || '',
      phone: userData.phone || ''
    }
  } catch (error) {
    console.error('Erreur chargement profil:', error)
    message.value = { type: 'error', text: 'Erreur lors du chargement du profil' }
  } finally {
    isLoading.value = false
  }
}

const saveProfile = async () => {
  isSaving.value = true
  message.value = { type: '', text: '' }

  try {
    await userService.updateProfile(profile.value)
    message.value = { type: 'success', text: '✅ Profil mis à jour avec succès !' }
    // Mettre à jour le store
    authStore.user.value = { ...authStore.user.value, ...profile.value }
    localStorage.setItem('user', JSON.stringify(authStore.user.value))
    setTimeout(() => { message.value = { type: '', text: '' } }, 3000)
  } catch (error) {
    console.error('Erreur sauvegarde:', error)
    message.value = { type: 'error', text: error.response?.data?.message || 'Erreur lors de la sauvegarde' }
  } finally {
    isSaving.value = false
  }
}

const resetForm = () => {
  loadProfile()
}

const changePassword = async () => {
  if (passwordForm.value.password !== passwordForm.value.password_confirmation) {
    message.value = { type: 'error', text: '❌ Les mots de passe ne correspondent pas' }
    return
  }

  if (passwordForm.value.password.length < 8) {
    message.value = { type: 'error', text: '❌ Le mot de passe doit contenir au moins 8 caractères' }
    return
  }

  isChangingPassword.value = true
  message.value = { type: '', text: '' }

  try {
    await userService.changePassword(passwordForm.value)
    message.value = { type: 'success', text: '✅ Mot de passe changé avec succès !' }
    passwordForm.value = { current_password: '', password: '', password_confirmation: '' }
    setTimeout(() => { message.value = { type: '', text: '' } }, 3000)
  } catch (error) {
    console.error('Erreur changement mot de passe:', error)
    message.value = { type: 'error', text: error.response?.data?.message || 'Erreur lors du changement de mot de passe' }
  } finally {
    isChangingPassword.value = false
  }
}

const uploadAvatar = () => {
  // Implémenter l'upload d'avatar
  alert('Fonctionnalité à venir')
}

onMounted(() => {
  loadProfile()
})
</script>
