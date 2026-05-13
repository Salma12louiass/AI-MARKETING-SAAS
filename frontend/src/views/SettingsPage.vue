<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-3xl font-bold">⚙️ Paramètres</h1>
      <p class="text-gray-600 dark:text-gray-400 mt-1">Gérez vos préférences et la configuration de votre compte</p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-4 gap-6">
      <!-- Menu latéral -->
      <div class="lg:col-span-1">
        <div class="bg-white dark:bg-dark-200 rounded-2xl p-4 sticky top-24 shadow-sm">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            @click="activeTab = tab.id"
            :class="activeTab === tab.id ? 'gradient-bg text-white' : 'hover:bg-gray-100 dark:hover:bg-dark-100 text-gray-700 dark:text-gray-300'"
            class="w-full text-left px-4 py-3 rounded-xl transition mb-1"
          >
            <span class="mr-3">{{ tab.icon }}</span>
            {{ tab.name }}
          </button>
        </div>
      </div>

      <!-- Contenu -->
      <div class="lg:col-span-3">
        <!-- Préférences -->
        <div v-if="activeTab === 'preferences'" class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
          <h2 class="text-xl font-semibold mb-6">Préférences d'affichage</h2>
          <div class="space-y-4">
            <!-- Mode sombre - Switch principal -->
            <div class="flex items-center justify-between py-4 border-b border-gray-200 dark:border-dark-300">
              <div>
                <p class="font-medium text-gray-900 dark:text-white">Mode sombre</p>
                <p class="text-sm text-gray-500 dark:text-gray-400">Interface sombre pour une meilleure expérience visuelle</p>
              </div>
              <button
                @click="themeStore.toggleDarkMode"
                class="relative inline-flex h-7 w-14 items-center rounded-full transition-all duration-300 focus:outline-none"
                :class="themeStore.isDarkMode ? 'bg-primary-600' : 'bg-gray-300'"
              >
                <span
                  class="inline-block h-5 w-5 transform rounded-full bg-white transition-all duration-300 shadow-md"
                  :class="themeStore.isDarkMode ? 'translate-x-8' : 'translate-x-1'"
                >
                  <span class="absolute inset-0 flex items-center justify-center text-xs">
                    {{ themeStore.isDarkMode ? '🌙' : '☀️' }}
                  </span>
                </span>
              </button>
            </div>

            <div class="flex items-center justify-between py-4 border-b border-gray-200 dark:border-dark-300">
              <div>
                <p class="font-medium text-gray-900 dark:text-white">Notifications email</p>
                <p class="text-sm text-gray-500 dark:text-gray-400">Recevez des alertes par email</p>
              </div>
              <button
                @click="toggleEmailNotifications"
                class="relative inline-flex h-6 w-11 items-center rounded-full transition-all duration-300"
                :class="emailNotifications ? 'bg-primary-600' : 'bg-gray-300'"
              >
                <span
                  class="inline-block h-4 w-4 transform rounded-full bg-white transition-all duration-300"
                  :class="emailNotifications ? 'translate-x-6' : 'translate-x-1'"
                ></span>
              </button>
            </div>

            <div class="flex items-center justify-between py-4 border-b border-gray-200 dark:border-dark-300">
              <div>
                <p class="font-medium text-gray-900 dark:text-white">Notifications push</p>
                <p class="text-sm text-gray-500 dark:text-gray-400">Notifications directement dans le navigateur</p>
              </div>
              <button
                @click="togglePushNotifications"
                class="relative inline-flex h-6 w-11 items-center rounded-full transition-all duration-300"
                :class="pushNotifications ? 'bg-primary-600' : 'bg-gray-300'"
              >
                <span
                  class="inline-block h-4 w-4 transform rounded-full bg-white transition-all duration-300"
                  :class="pushNotifications ? 'translate-x-6' : 'translate-x-1'"
                ></span>
              </button>
            </div>

            <div class="flex items-center justify-between py-4">
              <div>
                <p class="font-medium text-gray-900 dark:text-white">Langue</p>
                <p class="text-sm text-gray-500 dark:text-gray-400">Langue de l'interface</p>
              </div>
              <select v-model="language" class="px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 text-gray-900 dark:text-white">
                <option value="fr">Français</option>
                <option value="en">English</option>
                <option value="ar">العربية</option>
              </select>
            </div>
          </div>
        </div>

        <!-- Profil - Utilisation des vraies données du store -->
        <div v-if="activeTab === 'profile'" class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
          <h2 class="text-xl font-semibold mb-6">Informations personnelles</h2>
          <form @submit.prevent="saveProfile" class="space-y-4">
            <div class="flex items-center space-x-6 mb-6">
              <div class="w-24 h-24 gradient-bg rounded-full flex items-center justify-center text-3xl text-white font-bold">
                {{ authStore.userInitials || '?' }}
              </div>
              <div>
                <button class="px-4 py-2 bg-gray-100 dark:bg-dark-100 rounded-lg text-sm text-gray-700 dark:text-gray-300">Changer photo</button>
                <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">JPG, PNG ou GIF. Max 2MB.</p>
              </div>
            </div>
            <div class="grid md:grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium mb-2 text-gray-700 dark:text-gray-300">Nom complet</label>
                <input v-model="profileForm.name" type="text" class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 text-gray-900 dark:text-white">
              </div>
              <div>
                <label class="block text-sm font-medium mb-2 text-gray-700 dark:text-gray-300">Email</label>
                <input v-model="profileForm.email" type="email" class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 text-gray-900 dark:text-white">
              </div>
              <div>
                <label class="block text-sm font-medium mb-2 text-gray-700 dark:text-gray-300">Entreprise</label>
                <input v-model="profileForm.company" type="text" class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 text-gray-900 dark:text-white">
              </div>
              <div>
                <label class="block text-sm font-medium mb-2 text-gray-700 dark:text-gray-300">Téléphone</label>
                <input v-model="profileForm.phone" type="tel" class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 text-gray-900 dark:text-white">
              </div>
            </div>
            <button type="submit" class="px-6 py-2 gradient-bg text-white rounded-lg hover:shadow-lg transition">Sauvegarder</button>
          </form>
        </div>

        <!-- Sécurité -->
        <div v-if="activeTab === 'security'" class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
          <h2 class="text-xl font-semibold mb-6">Sécurité</h2>
          <form @submit.prevent="changePassword" class="space-y-4">
            <div>
              <label class="block text-sm font-medium mb-2 text-gray-700 dark:text-gray-300">Mot de passe actuel</label>
              <input type="password" v-model="passwordForm.current_password" class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 text-gray-900 dark:text-white">
            </div>
            <div>
              <label class="block text-sm font-medium mb-2 text-gray-700 dark:text-gray-300">Nouveau mot de passe</label>
              <input type="password" v-model="passwordForm.password" class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 text-gray-900 dark:text-white">
            </div>
            <div>
              <label class="block text-sm font-medium mb-2 text-gray-700 dark:text-gray-300">Confirmer le mot de passe</label>
              <input type="password" v-model="passwordForm.password_confirmation" class="w-full px-4 py-2 border border-gray-300 dark:border-dark-300 rounded-lg bg-white dark:bg-dark-100 text-gray-900 dark:text-white">
            </div>
            <button type="submit" class="px-6 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition">Changer le mot de passe</button>
          </form>
        </div>

        <!-- API -->
        <div v-if="activeTab === 'api'" class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
          <h2 class="text-xl font-semibold mb-6">Clés API</h2>
          <div class="bg-yellow-50 dark:bg-yellow-900/20 p-4 rounded-lg mb-4">
            <p class="text-sm text-yellow-800 dark:text-yellow-200">⚠️ Gardez vos clés API confidentielles. Ne les partagez jamais publiquement.</p>
          </div>
          <div class="border border-gray-200 dark:border-dark-300 rounded-lg overflow-hidden">
            <div class="flex justify-between items-center p-4 bg-gray-50 dark:bg-dark-100">
              <div>
                <p class="font-medium text-gray-900 dark:text-white">Clé API par défaut</p>
                <code class="text-sm text-gray-600 dark:text-gray-400">pk_live_••••••••1234</code>
              </div>
              <div class="flex space-x-2">
                <button class="text-gray-600 dark:text-gray-400 hover:text-gray-800">📋</button>
                <button class="text-red-600 hover:text-red-700">⟳</button>
              </div>
            </div>
          </div>
          <button class="mt-4 text-primary-600 hover:text-primary-700">+ Créer une nouvelle clé API</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useThemeStore } from '../stores/theme'
import { useAuthStore } from '../stores/auth'
import api from '../services/api'

const themeStore = useThemeStore()
const authStore = useAuthStore()

const activeTab = ref('preferences')
const emailNotifications = ref(true)
const pushNotifications = ref(false)
const language = ref('fr')
const isLoading = ref(false)
const message = ref({ type: '', text: '' })

const tabs = [
  { id: 'preferences', name: 'Préférences', icon: '⚙️' },
  { id: 'profile', name: 'Profil', icon: '👤' },
  { id: 'security', name: 'Sécurité', icon: '🔒' },
  { id: 'api', name: 'API', icon: '🔑' }
]

// Formulaire profil - initialisé avec les données du store
const profileForm = ref({
  name: '',
  email: '',
  company: '',
  phone: ''
})

// Formulaire mot de passe
const passwordForm = ref({
  current_password: '',
  password: '',
  password_confirmation: ''
})

// Mettre à jour le formulaire quand les données utilisateur changent
watch(() => authStore.user, (newUser) => {
  if (newUser) {
    profileForm.value = {
      name: newUser.name || newUser.first_name || '',
      email: newUser.email || '',
      company: newUser.company || '',
      phone: newUser.phone || ''
    }
  }
}, { immediate: true, deep: true })

// Sauvegarder le profil
const saveProfile = async () => {
  isLoading.value = true
  message.value = { type: '', text: '' }

  try {
    const response = await api.put('/auth/profile', {
      name: profileForm.value.name,
      email: profileForm.value.email,
      company: profileForm.value.company,
      phone: profileForm.value.phone
    })

    // Mettre à jour le store
    if (response.data?.data?.user || response.data?.user) {
      const updatedUser = response.data.data?.user || response.data.user
      authStore.user.value = updatedUser
      localStorage.setItem('user', JSON.stringify(updatedUser))
    }

    message.value = { type: 'success', text: '✅ Profil mis à jour avec succès !' }
    setTimeout(() => { message.value = { type: '', text: '' } }, 3000)
  } catch (error) {
    console.error('Erreur sauvegarde profil:', error)
    message.value = { type: 'error', text: error.response?.data?.message || 'Erreur lors de la sauvegarde' }
  } finally {
    isLoading.value = false
  }
}

// Changer le mot de passe
const changePassword = async () => {
  if (passwordForm.value.password !== passwordForm.value.password_confirmation) {
    message.value = { type: 'error', text: '❌ Les mots de passe ne correspondent pas' }
    return
  }

  if (passwordForm.value.password.length < 8) {
    message.value = { type: 'error', text: '❌ Le mot de passe doit contenir au moins 8 caractères' }
    return
  }

  isLoading.value = true
  message.value = { type: '', text: '' }

  try {
    await api.post('/auth/change-password', {
      current_password: passwordForm.value.current_password,
      password: passwordForm.value.password,
      password_confirmation: passwordForm.value.password_confirmation
    })

    message.value = { type: 'success', text: '✅ Mot de passe changé avec succès !' }
    passwordForm.value = { current_password: '', password: '', password_confirmation: '' }
    setTimeout(() => { message.value = { type: '', text: '' } }, 3000)
  } catch (error) {
    console.error('Erreur changement mot de passe:', error)
    message.value = { type: 'error', text: error.response?.data?.message || 'Erreur lors du changement de mot de passe' }
  } finally {
    isLoading.value = false
  }
}

const toggleEmailNotifications = () => {
  emailNotifications.value = !emailNotifications.value
  // Sauvegarder la préférence dans localStorage ou API
  localStorage.setItem('email_notifications', emailNotifications.value)
}

const togglePushNotifications = () => {
  pushNotifications.value = !pushNotifications.value
  localStorage.setItem('push_notifications', pushNotifications.value)
}

// Charger les préférences
onMounted(() => {
  const savedEmailNotif = localStorage.getItem('email_notifications')
  const savedPushNotif = localStorage.getItem('push_notifications')
  const savedLanguage = localStorage.getItem('language')

  if (savedEmailNotif !== null) emailNotifications.value = savedEmailNotif === 'true'
  if (savedPushNotif !== null) pushNotifications.value = savedPushNotif === 'true'
  if (savedLanguage) language.value = savedLanguage
})

// Sauvegarder la langue
watch(language, (newLang) => {
  localStorage.setItem('language', newLang)
})
</script>
