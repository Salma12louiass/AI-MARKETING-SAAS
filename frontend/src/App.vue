<template>
  <router-view v-if="isReady" />
  <div v-else class="min-h-screen flex items-center justify-center">
    <div class="text-center">
      <div class="w-16 h-16 border-4 border-primary-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
      <p class="text-gray-600">Chargement...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from './stores/auth'

const authStore = useAuthStore()
const isReady = ref(false)

onMounted(async () => {
  console.log('[App] Initialisation...')
  authStore.initAuth()
  await authStore.checkAuth()
  isReady.value = true
  console.log('[App] Prêt, utilisateur:', authStore.user)
})
</script>
