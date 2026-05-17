<template>
  <div class="space-y-6">
    <!-- Header -->
    <div>
      <h1 class="text-3xl font-bold text-white">⚙️ Paramètres</h1>
      <p class="text-gray-400 mt-1">Gérez vos préférences et la configuration de votre compte</p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-4 gap-6">
      <!-- Menu latéral -->
      <div class="lg:col-span-1">
        <div class="card p-2 sticky top-24">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            @click="activeTab = tab.id"
            :class="activeTab === tab.id ? 'tab-active' : 'tab-inactive'"
            class="w-full text-left px-4 py-3 rounded-xl transition-all duration-300 mb-1"
          >
            <span class="mr-3 text-xl">{{ tab.icon }}</span>
            <span>{{ tab.name }}</span>
          </button>
        </div>
      </div>

      <!-- Contenu -->
      <div class="lg:col-span-3">
        <!-- Message de succès/erreur -->
        <div
          v-if="message.text"
          :class="message.type === 'success' ? 'success-message' : 'error-message'"
          class="flex items-center gap-3 px-4 py-3 rounded-xl mb-6"
        >
          <span v-if="message.type === 'success'">✅</span>
          <span v-else>❌</span>
          <p class="flex-1">{{ message.text }}</p>
          <button @click="message = { type: '', text: '' }" class="text-gray-400 hover:text-gray-600">✕</button>
        </div>

        <!-- Préférences -->
        <div v-if="activeTab === 'preferences'" class="card p-6">
          <h2 class="text-xl font-semibold text-white mb-6 flex items-center gap-2">
            <span class="text-2xl">⚙️</span>
            Préférences d'affichage
          </h2>
          <div class="space-y-4">
            <!-- Mode sombre - Switch principal -->
            <div class="preference-item">
              <div>
                <p class="font-medium text-white">Mode sombre</p>
                <p class="text-sm text-gray-400">Interface sombre pour une meilleure expérience visuelle</p>
              </div>
              <button
                @click="themeStore.toggleDarkMode"
                class="toggle-switch"
                :class="themeStore.isDarkMode ? 'active' : ''"
              >
                <span class="toggle-knob">
                  {{ themeStore.isDarkMode ? '🌙' : '☀️' }}
                </span>
              </button>
            </div>

            <div class="preference-item">
              <div>
                <p class="font-medium text-white">Notifications email</p>
                <p class="text-sm text-gray-400">Recevez des alertes par email</p>
              </div>
              <button
                @click="toggleEmailNotifications"
                class="toggle-switch"
                :class="emailNotifications ? 'active' : ''"
              >
                <span class="toggle-knob"></span>
              </button>
            </div>

            <div class="preference-item">
              <div>
                <p class="font-medium text-white">Notifications push</p>
                <p class="text-sm text-gray-400">Notifications directement dans le navigateur</p>
              </div>
              <button
                @click="togglePushNotifications"
                class="toggle-switch"
                :class="pushNotifications ? 'active' : ''"
              >
                <span class="toggle-knob"></span>
              </button>
            </div>

            <div class="preference-item">
              <div>
                <p class="font-medium text-white">Langue</p>
                <p class="text-sm text-gray-400">Langue de l'interface</p>
              </div>
              <select v-model="language" class="input w-32">
                <option value="fr">🇫🇷 Français</option>
                <option value="en">🇬🇧 English</option>
                <option value="ar">🇸🇦 العربية</option>
              </select>
            </div>
          </div>
        </div>

        <!-- Profil -->
        <div v-if="activeTab === 'profile'" class="card p-6">
          <h2 class="text-xl font-semibold text-white mb-6 flex items-center gap-2">
            <span class="text-2xl">👤</span>
            Informations personnelles
          </h2>
          <form @submit.prevent="saveProfile" class="space-y-6">
            <div class="flex items-center gap-6 pb-6 border-b border-white/10">
              <div class="avatar-large gradient-bg">
                {{ authStore.userInitials || '?' }}
              </div>
              <div>
                <button type="button" class="btn-secondary !py-2 !px-4 text-sm">
                  📷 Changer photo
                </button>
                <p class="text-xs text-gray-500 mt-2">JPG, PNG ou GIF. Max 2MB.</p>
              </div>
            </div>
            <div class="grid md:grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Nom complet</label>
                <input v-model="profileForm.name" type="text" class="input" placeholder="Jean Dupont">
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Email</label>
                <input v-model="profileForm.email" type="email" class="input" placeholder="jean@exemple.com">
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Entreprise</label>
                <input v-model="profileForm.company" type="text" class="input" placeholder="Nom de votre entreprise">
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Téléphone</label>
                <input v-model="profileForm.phone" type="tel" class="input" placeholder="+33 6 12 34 56 78">
              </div>
            </div>
            <div class="flex gap-3 pt-4">
              <button type="submit" :disabled="isLoading" class="btn-primary">
                <span v-if="isLoading" class="inline-flex items-center gap-2">
                  <span class="spinner !w-4 !h-4"></span>
                  Sauvegarde...
                </span>
                <span v-else>💾 Sauvegarder</span>
              </button>
              <button type="button" @click="resetProfileForm" class="btn-secondary">
                Annuler
              </button>
            </div>
          </form>
        </div>

        <!-- Sécurité -->
        <div v-if="activeTab === 'security'" class="card p-6">
          <h2 class="text-xl font-semibold text-white mb-6 flex items-center gap-2">
            <span class="text-2xl">🔒</span>
            Sécurité
          </h2>
          <form @submit.prevent="changePassword" class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">Mot de passe actuel</label>
              <div class="relative">
                <input
                  :type="showCurrentPassword ? 'text' : 'password'"
                  v-model="passwordForm.current_password"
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
                  :type="showNewPassword ? 'text' : 'password'"
                  v-model="passwordForm.password"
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
                  :type="showConfirmPassword ? 'text' : 'password'"
                  v-model="passwordForm.password_confirmation"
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
            <button type="submit" :disabled="isLoading" class="btn-danger">
              <span v-if="isLoading" class="inline-flex items-center gap-2">
                <span class="spinner !w-4 !h-4"></span>
                Changement...
              </span>
              <span v-else>🔑 Changer le mot de passe</span>
            </button>
          </form>
        </div>

        <!-- API -->
        <div v-if="activeTab === 'api'" class="card p-6">
          <h2 class="text-xl font-semibold text-white mb-6 flex items-center gap-2">
            <span class="text-2xl">🔑</span>
            Clés API
          </h2>
          <div class="warning-box mb-6">
            <span class="text-xl">⚠️</span>
            <p class="text-sm">Gardez vos clés API confidentielles. Ne les partagez jamais publiquement.</p>
          </div>
          <div class="api-key-item">
            <div>
              <p class="font-medium text-white">Clé API par défaut</p>
              <code class="text-sm text-gray-400 font-mono">pk_live_••••••••••••1234</code>
            </div>
            <div class="flex gap-2">
              <button @click="copyApiKey" class="icon-btn-sm" title="Copier">
                📋
              </button>
              <button class="icon-btn-sm" title="Régénérer">
                ⟳
              </button>
            </div>
          </div>
          <button class="btn-outline mt-6 w-full">
            + Créer une nouvelle clé API
          </button>
          <p class="text-xs text-gray-500 text-center mt-4">
            Les clés API vous permettent d'accéder à nos services via l'API REST
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useThemeStore } from '../stores/theme'
import { useAuthStore } from '../stores/auth'
import { useNotificationStore } from '../stores/notification'
import api from '../services/api'

const themeStore = useThemeStore()
const authStore = useAuthStore()
const notificationStore = useNotificationStore()

const activeTab = ref('preferences')
const emailNotifications = ref(true)
const pushNotifications = ref(false)
const language = ref('fr')
const isLoading = ref(false)
const message = ref({ type: '', text: '' })

// Password visibility toggles
const showCurrentPassword = ref(false)
const showNewPassword = ref(false)
const showConfirmPassword = ref(false)

const tabs = [
  { id: 'preferences', name: 'Préférences', icon: '⚙️' },
  { id: 'profile', name: 'Profil', icon: '👤' },
  { id: 'security', name: 'Sécurité', icon: '🔒' },
  { id: 'api', name: 'API', icon: '🔑' }
]

// Formulaire profil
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

const resetProfileForm = () => {
  if (authStore.user) {
    profileForm.value = {
      name: authStore.user.name || authStore.user.first_name || '',
      email: authStore.user.email || '',
      company: authStore.user.company || '',
      phone: authStore.user.phone || ''
    }
  }
  notificationStore.notifyInfo('Formulaire réinitialisé')
}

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
      authStore.user = updatedUser
      localStorage.setItem('user', JSON.stringify(updatedUser))
    }

    notificationStore.notifySuccess('Profil mis à jour avec succès !')
    setTimeout(() => { message.value = { type: '', text: '' } }, 3000)
  } catch (error) {
    console.error('Erreur sauvegarde profil:', error)
    notificationStore.notifyError(error.response?.data?.message || 'Erreur lors de la sauvegarde')
  } finally {
    isLoading.value = false
  }
}

// Changer le mot de passe
const changePassword = async () => {
  if (passwordForm.value.password !== passwordForm.value.password_confirmation) {
    notificationStore.notifyError('Les mots de passe ne correspondent pas')
    return
  }

  if (passwordForm.value.password.length < 8) {
    notificationStore.notifyError('Le mot de passe doit contenir au moins 8 caractères')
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

    notificationStore.notifySuccess('Mot de passe changé avec succès !')
    passwordForm.value = { current_password: '', password: '', password_confirmation: '' }
    setTimeout(() => { message.value = { type: '', text: '' } }, 3000)
  } catch (error) {
    console.error('Erreur changement mot de passe:', error)
    notificationStore.notifyError(error.response?.data?.message || 'Erreur lors du changement de mot de passe')
  } finally {
    isLoading.value = false
  }
}

const toggleEmailNotifications = () => {
  emailNotifications.value = !emailNotifications.value
  localStorage.setItem('email_notifications', emailNotifications.value)
  notificationStore.notifyInfo(emailNotifications.value ? 'Notifications email activées' : 'Notifications email désactivées')
}

const togglePushNotifications = () => {
  pushNotifications.value = !pushNotifications.value
  localStorage.setItem('push_notifications', pushNotifications.value)
  notificationStore.notifyInfo(pushNotifications.value ? 'Notifications push activées' : 'Notifications push désactivées')
}

const copyApiKey = () => {
  navigator.clipboard.writeText('pk_live_••••••••••••1234')
  notificationStore.notifySuccess('Clé API copiée dans le presse-papier')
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

/* Tab buttons */
.tab-active {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white;
  box-shadow: 0 5px 15px -5px rgba(59, 130, 246, 0.4);
}

.tab-inactive {
  color: #a1a1aa;
}

.tab-inactive:hover {
  background: rgba(255, 255, 255, 0.05);
  color: white;
}

/* Preference items */
.preference-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.preference-item:last-child {
  border-bottom: none;
}

/* Toggle Switch */
.toggle-switch {
  position: relative;
  display: inline-flex;
  height: 28px;
  width: 56px;
  align-items: center;
  border-radius: 9999px;
  transition: all 0.3s ease;
  background-color: #3a3a4a;
  cursor: pointer;
}

.toggle-switch.active {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
}

.toggle-knob {
  display: inline-block;
  height: 22px;
  width: 22px;
  transform: translateX(3px);
  border-radius: 9999px;
  background-color: white;
  transition: all 0.3s ease;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}

.toggle-switch.active .toggle-knob {
  transform: translateX(31px);
}

/* Avatar */
.avatar-large {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  font-weight: bold;
  color: white;
  box-shadow: 0 10px 25px -5px rgba(59, 130, 246, 0.4);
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

/* Warning box */
.warning-box {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 16px;
  background: rgba(234, 179, 8, 0.1);
  border: 1px solid rgba(234, 179, 8, 0.3);
  border-radius: 12px;
  color: #eab308;
}

/* API Key Item */
.api-key-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 12px;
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

.btn-outline {
  padding: 10px 24px;
  background: transparent;
  border: 1px solid rgba(59, 130, 246, 0.5);
  border-radius: 10px;
  color: #3b82f6;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-outline:hover {
  background: rgba(59, 130, 246, 0.1);
  border-color: #3b82f6;
}

/* Icon button small */
.icon-btn-sm {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #a1a1aa;
  cursor: pointer;
  transition: all 0.3s ease;
}

.icon-btn-sm:hover {
  background: rgba(59, 130, 246, 0.2);
  color: white;
  border-color: rgba(59, 130, 246, 0.3);
}

/* Password strength */
.password-strength {
  margin-top: 8px;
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

/* Responsive */
@media (max-width: 768px) {
  .preference-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .api-key-item {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
}
</style>
