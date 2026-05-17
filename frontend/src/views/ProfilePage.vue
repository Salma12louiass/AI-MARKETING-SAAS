<template>
  <div class="space-y-6">
    <!-- Header -->
    <div>
      <h1 class="text-3xl font-bold text-white">👤 Mon profil</h1>
      <p class="text-gray-400 mt-1">Gérez vos informations personnelles</p>
    </div>

    <div v-if="isLoading" class="flex justify-center py-12">
      <div class="spinner !w-12 !h-12 border-4 border-primary-500 border-t-transparent"></div>
    </div>

    <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Sidebar profil -->
      <div class="lg:col-span-1">
        <div class="card p-6 text-center sticky top-24">
          <div class="relative inline-block group">
            <div class="avatar-gradient w-32 h-32 rounded-full mx-auto flex items-center justify-center text-5xl text-white font-bold mb-4">
              {{ userInitials }}
            </div>
            <button
              @click="uploadAvatar"
              class="avatar-edit-btn absolute bottom-0 right-0 p-2 rounded-full transition-all duration-300"
            >
              📷
            </button>
          </div>
          <h2 class="text-xl font-semibold text-white mt-2">{{ profile.name || 'Utilisateur' }}</h2>
          <p class="text-gray-400">{{ profile.email }}</p>
          <p v-if="profile.company" class="text-sm text-gray-500 mt-1">{{ profile.company }}</p>

          <div class="mt-4 pt-4 border-t border-white/10">
            <div class="flex justify-between text-sm mb-3">
              <span class="text-gray-500">Membre depuis</span>
              <span class="font-medium text-white">{{ memberSince }}</span>
            </div>
            <div class="flex justify-between text-sm mb-3">
              <span class="text-gray-500">Rôle</span>
              <span class="badge text-primary-500 bg-primary-500/10 border-primary-500/20">{{ userRole }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-gray-500">Crédits restants</span>
              <span class="text-xl font-bold text-primary-400">{{ creditsStore.credits }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Form profil -->
      <div class="lg:col-span-2 space-y-6">
        <!-- Message de succès/erreur -->
        <div
          v-if="message.text"
          :class="message.type === 'success' ? 'success-message' : 'error-message'"
          class="flex items-center gap-3 px-4 py-3 rounded-xl"
        >
          <span v-if="message.type === 'success'">✅</span>
          <span v-else>❌</span>
          <p class="flex-1">{{ message.text }}</p>
          <button @click="message = { type: '', text: '' }" class="text-gray-400 hover:text-gray-600">✕</button>
        </div>

        <!-- Informations personnelles -->
        <div class="card p-6">
          <h2 class="text-xl font-semibold text-white mb-6 flex items-center gap-2">
            <span class="text-2xl">👤</span>
            Informations du compte
          </h2>
          <form @submit.prevent="saveProfile" class="space-y-4">
            <div class="grid md:grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Nom complet</label>
                <input
                  v-model="profile.name"
                  type="text"
                  required
                  class="input"
                  placeholder="Jean Dupont"
                >
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Email</label>
                <input
                  v-model="profile.email"
                  type="email"
                  required
                  class="input"
                  placeholder="jean@exemple.com"
                >
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Entreprise</label>
                <input
                  v-model="profile.company"
                  type="text"
                  class="input"
                  placeholder="Nom de votre entreprise"
                >
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Téléphone</label>
                <input
                  v-model="profile.phone"
                  type="tel"
                  class="input"
                  placeholder="+33 6 12 34 56 78"
                >
              </div>
            </div>

            <div class="flex gap-3 pt-4">
              <button type="submit" :disabled="isSaving" class="btn-primary">
                <span v-if="isSaving" class="inline-flex items-center gap-2">
                  <span class="spinner !w-4 !h-4"></span>
                  Sauvegarde...
                </span>
                <span v-else>💾 Sauvegarder</span>
              </button>
              <button type="button" @click="resetForm" class="btn-secondary">
                Annuler
              </button>
            </div>
          </form>
        </div>

        <!-- Changement mot de passe -->
        <div class="card p-6">
          <h2 class="text-xl font-semibold text-white mb-6 flex items-center gap-2">
            <span class="text-2xl">🔒</span>
            Changer le mot de passe
          </h2>
          <form @submit.prevent="changePassword" class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">Mot de passe actuel</label>
              <div class="relative">
                <input
                  v-model="passwordForm.current_password"
                  :type="showCurrentPassword ? 'text' : 'password'"
                  required
                  class="input pr-10"
                  placeholder="Votre mot de passe actuel"
                >
                <button
                  type="button"
                  @click="showCurrentPassword = !showCurrentPassword"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300"
                >
                  👁️
                </button>
              </div>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">Nouveau mot de passe</label>
              <div class="relative">
                <input
                  v-model="passwordForm.password"
                  :type="showNewPassword ? 'text' : 'password'"
                  required
                  class="input pr-10"
                  placeholder="Nouveau mot de passe"
                >
                <button
                  type="button"
                  @click="showNewPassword = !showNewPassword"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300"
                >
                  👁️
                </button>
              </div>
              <p class="text-xs text-gray-500 mt-1">Minimum 8 caractères, une majuscule et un chiffre</p>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">Confirmer le mot de passe</label>
              <div class="relative">
                <input
                  v-model="passwordForm.password_confirmation"
                  :type="showConfirmPassword ? 'text' : 'password'"
                  required
                  class="input pr-10"
                  placeholder="Confirmer le mot de passe"
                >
                <button
                  type="button"
                  @click="showConfirmPassword = !showConfirmPassword"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300"
                >
                  👁️
                </button>
              </div>
            </div>
            <div v-if="passwordStrength" class="password-strength">
              <div class="flex items-center gap-2">
                <span class="text-xs text-gray-500">Force du mot de passe:</span>
                <div class="flex-1 h-1.5 bg-dark-300 rounded-full overflow-hidden">
                  <div
                    class="h-full transition-all duration-300 rounded-full"
                    :class="strengthClass"
                    :style="{ width: strengthPercentage + '%' }"
                  ></div>
                </div>
                <span class="text-xs" :class="strengthColor">{{ strengthLabel }}</span>
              </div>
            </div>
            <button type="submit" :disabled="isChangingPassword" class="btn-danger">
              <span v-if="isChangingPassword" class="inline-flex items-center gap-2">
                <span class="spinner !w-4 !h-4"></span>
                Changement...
              </span>
              <span v-else>🔑 Changer le mot de passe</span>
            </button>
          </form>
        </div>

        <!-- Session info -->
        <div class="card p-6">
          <h2 class="text-xl font-semibold text-white mb-4 flex items-center gap-2">
            <span class="text-2xl">🖥️</span>
            Session en cours
          </h2>
          <div class="flex items-center justify-between p-3 bg-white/5 rounded-xl">
            <div>
              <p class="text-sm text-gray-400">Connecté en tant que</p>
              <p class="font-medium text-white">{{ profile.email }}</p>
            </div>
            <button
              @click="authStore.logout"
              class="px-4 py-2 bg-red-500/20 text-red-400 rounded-lg hover:bg-red-500/30 transition-all duration-300"
            >
              🚪 Se déconnecter
            </button>
          </div>
          <p class="text-xs text-gray-500 mt-3 text-center">
            Dernière connexion: {{ lastLogin }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useCreditsStore } from '../stores/credits'
import { useNotificationStore } from '../stores/notification'
import userService from '../services/userService'

const authStore = useAuthStore()
const creditsStore = useCreditsStore()
const notificationStore = useNotificationStore()

const isLoading = ref(true)
const isSaving = ref(false)
const isChangingPassword = ref(false)
const showCurrentPassword = ref(false)
const showNewPassword = ref(false)
const showConfirmPassword = ref(false)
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

// Password strength calculator
const passwordStrength = computed(() => {
  const pwd = passwordForm.value.password
  if (!pwd) return false
  let strength = 0
  if (pwd.length >= 8) strength++
  if (pwd.match(/[A-Z]/)) strength++
  if (pwd.match(/[0-9]/)) strength++
  if (pwd.match(/[^A-Za-z0-9]/)) strength++
  return { score: strength, max: 4 }
})

const strengthPercentage = computed(() => {
  if (!passwordStrength.value) return 0
  return (passwordStrength.value.score / passwordStrength.value.max) * 100
})

const strengthLabel = computed(() => {
  const score = passwordStrength.value?.score || 0
  const labels = ['Très faible', 'Faible', 'Moyen', 'Fort', 'Très fort']
  return labels[score]
})

const strengthColor = computed(() => {
  const score = passwordStrength.value?.score || 0
  const colors = ['text-red-400', 'text-orange-400', 'text-yellow-400', 'text-green-400', 'text-emerald-400']
  return colors[score]
})

const strengthClass = computed(() => {
  const score = passwordStrength.value?.score || 0
  const classes = ['bg-red-500', 'bg-orange-500', 'bg-yellow-500', 'bg-green-500', 'bg-emerald-500']
  return classes[score]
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
  const email = profile.value.email
  if (email) {
    return email.substring(0, 2).toUpperCase()
  }
  return '?'
})

const memberSince = computed(() => {
  if (authStore.user?.created_at) {
    return new Date(authStore.user.created_at).toLocaleDateString('fr-FR', { month: 'long', year: 'numeric' })
  }
  return 'Nouveau membre'
})

const lastLogin = computed(() => {
  if (authStore.user?.last_login_at) {
    return new Date(authStore.user.last_login_at).toLocaleString('fr-FR', {
      day: 'numeric',
      month: 'long',
      hour: '2-digit',
      minute: '2-digit'
    })
  }
  return 'Aujourd\'hui'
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
    notificationStore.notifyError('Erreur lors du chargement du profil')
  } finally {
    isLoading.value = false
  }
}

const saveProfile = async () => {
  isSaving.value = true
  message.value = { type: '', text: '' }

  try {
    await userService.updateProfile(profile.value)
    notificationStore.notifySuccess('Profil mis à jour avec succès !')
    // Mettre à jour le store
    authStore.user = { ...authStore.user, ...profile.value }
    localStorage.setItem('user', JSON.stringify(authStore.user))
    setTimeout(() => { message.value = { type: '', text: '' } }, 3000)
  } catch (error) {
    console.error('Erreur sauvegarde:', error)
    notificationStore.notifyError(error.response?.data?.message || 'Erreur lors de la sauvegarde')
  } finally {
    isSaving.value = false
  }
}

const resetForm = () => {
  loadProfile()
  notificationStore.notifyInfo('Formulaire réinitialisé')
}

const changePassword = async () => {
  if (passwordForm.value.password !== passwordForm.value.password_confirmation) {
    notificationStore.notifyError('Les mots de passe ne correspondent pas')
    return
  }

  if (passwordForm.value.password.length < 8) {
    notificationStore.notifyError('Le mot de passe doit contenir au moins 8 caractères')
    return
  }

  isChangingPassword.value = true
  message.value = { type: '', text: '' }

  try {
    await userService.changePassword(passwordForm.value)
    notificationStore.notifySuccess('Mot de passe changé avec succès !')
    passwordForm.value = { current_password: '', password: '', password_confirmation: '' }
    setTimeout(() => { message.value = { type: '', text: '' } }, 3000)
  } catch (error) {
    console.error('Erreur changement mot de passe:', error)
    notificationStore.notifyError(error.response?.data?.message || 'Erreur lors du changement de mot de passe')
  } finally {
    isChangingPassword.value = false
  }
}

const uploadAvatar = () => {
  notificationStore.notifyInfo('Fonctionnalité à venir dans une prochaine mise à jour')
}

onMounted(() => {
  loadProfile()
})
</script>

<style scoped>
/* Card styling */
.card {
  background: rgba(20, 20, 30, 0.8);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 1rem;
  transition: all 0.3s ease;
}

.card:hover {
  border-color: rgba(59, 130, 246, 0.3);
}

/* Avatar */
.avatar-gradient {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  box-shadow: 0 10px 25px -5px rgba(59, 130, 246, 0.4);
  transition: transform 0.3s ease;
}

.avatar-gradient:hover {
  transform: scale(1.05);
}

.avatar-edit-btn {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  border: 2px solid #1a1a2e;
  color: white;
  transition: all 0.3s ease;
}

.avatar-edit-btn:hover {
  transform: scale(1.1);
  box-shadow: 0 5px 15px -5px rgba(59, 130, 246, 0.5);
}

/* Badge */
.badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 500;
}

/* Messages */
.success-message {
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid rgba(34, 197, 94, 0.3);
  color: #22c55e;
}

.error-message {
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  color: #ef4444;
}

/* Input styling */
.input {
  width: 100%;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  color: white;
  transition: all 0.3s ease;
}

.input:focus {
  outline: none;
  border-color: #3b82f6;
  background: rgba(255, 255, 255, 0.08);
}

.input::placeholder {
  color: #52525b;
}

/* Button styles */
.btn-primary {
  padding: 10px 24px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  border: none;
  border-radius: 10px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px -5px rgba(59, 130, 246, 0.4);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary {
  padding: 10px 24px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
}

.btn-danger {
  padding: 10px 24px;
  background: rgba(239, 68, 68, 0.2);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 10px;
  color: #ef4444;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-danger:hover:not(:disabled) {
  background: rgba(239, 68, 68, 0.3);
  border-color: rgba(239, 68, 68, 0.5);
  transform: translateY(-2px);
}

.btn-danger:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Spinner */
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.spinner {
  display: inline-block;
  width: 20px;
  height: 20px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* Password strength */
.password-strength {
  margin-top: 8px;
}

/* Responsive */
@media (max-width: 640px) {
  .card {
    padding: 1rem;
  }

  .btn-primary, .btn-secondary, .btn-danger {
    padding: 8px 16px;
    font-size: 14px;
  }
}
</style>
