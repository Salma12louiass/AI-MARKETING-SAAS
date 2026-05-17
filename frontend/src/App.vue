<!-- frontend/src/App.vue -->
<template>
  <router-view v-if="isReady" />
  <div v-else class="min-h-screen flex items-center justify-center">
    <div class="text-center">
      <div class="w-16 h-16 border-4 border-primary-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
      <p class="text-gray-600">Chargement...</p>
    </div>
  </div>
  <ToastNotification />
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from './stores/auth'
import { useNotificationStore } from './stores/notification'
import generationStatusService from './services/generationStatus'
import ToastNotification from './components/common/ToastNotification.vue'

const authStore = useAuthStore()
const notificationStore = useNotificationStore()
const isReady = ref(false)

onMounted(async () => {
  console.log('[App] Initialisation...')
  authStore.initAuth()
  await authStore.checkAuth()

  generationStatusService.setNotificationStore(notificationStore)

  if (authStore.isAuthenticated) {
    await notificationStore.fetchNotifications()

    if (authStore.user?.credits_balance < 100) {
      window.toast?.warning('Crédits faibles', `Il vous reste ${authStore.user.credits_balance} crédits. Pensez à recharger !`)
    }
  }

  isReady.value = true
  console.log('[App] Prêt, utilisateur:', authStore.user)
})
</script>
