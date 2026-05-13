<template>
  <header class="bg-white dark:bg-dark-200 border-b border-gray-200 dark:border-dark-300 sticky top-0 z-30">
    <div class="flex items-center justify-between px-6 py-4">
      <h1 class="text-2xl font-semibold text-gray-800 dark:text-white">{{ pageTitle }}</h1>

      <div class="flex items-center space-x-4">
        <!-- User Menu -->
        <div class="relative" v-if="authStore.isInitialized && authStore.user">
          <button @click="toggleUserMenu" class="flex items-center space-x-3 p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-dark-300 transition-all">
            <div class="w-9 h-9 gradient-bg rounded-full flex items-center justify-center text-white font-semibold">
              {{ authStore.userInitials || '?' }}
            </div>
            <span class="hidden md:inline text-gray-700 dark:text-gray-300">{{ authStore.userName || authStore.userEmail?.split('@')[0] }}</span>
            <span class="text-sm text-gray-700 dark:text-gray-300 transition-transform" :class="{ 'rotate-180': showUserMenu }">▼</span>
          </button>

          <div v-if="showUserMenu" class="absolute right-0 mt-2 w-64 bg-white dark:bg-dark-200 rounded-lg shadow-xl border py-2 z-50">
            <div class="px-4 py-3 border-b">
              <div class="flex items-center space-x-3">
                <div class="w-10 h-10 gradient-bg rounded-full flex items-center justify-center text-white font-bold">
                  {{ authStore.userInitials || '?' }}
                </div>
                <div>
                  <p class="font-semibold">{{ authStore.userName || authStore.userEmail?.split('@')[0] }}</p>
                  <p class="text-xs text-gray-500">{{ authStore.userEmail }}</p>
                </div>
              </div>
            </div>

            <router-link to="/dashboard/profile" class="flex items-center space-x-3 px-4 py-3 hover:bg-gray-50" @click="closeUserMenu">
              <span class="text-xl">👤</span>
              <span>Mon profil</span>
            </router-link>

            <router-link to="/dashboard/settings" class="flex items-center space-x-3 px-4 py-3 hover:bg-gray-50" @click="closeUserMenu">
              <span class="text-xl">⚙️</span>
              <span>Paramètres</span>
            </router-link>

            <hr class="my-2">

            <button @click="handleLogout" class="flex items-center space-x-3 w-full text-left px-4 py-3 text-red-600 hover:bg-red-50">
              <span class="text-xl">🚪</span>
              <span>Déconnexion</span>
            </button>
          </div>
        </div>

        <div v-else-if="!authStore.isInitialized" class="flex items-center space-x-3">
          <div class="w-9 h-9 bg-gray-200 rounded-full animate-pulse"></div>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { useThemeStore } from '../../stores/theme'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const themeStore = useThemeStore()

const showUserMenu = ref(false)
const showNotifications = ref(false)

const pageTitle = computed(() => {
  const titles = {
    dashboard: 'Tableau de bord',
    profile: 'Mon profil',
    settings: 'Paramètres'
  }
  return titles[route.name] || 'Devosoft Brandkit'
})

const toggleUserMenu = () => {
  showUserMenu.value = !showUserMenu.value
}

const closeUserMenu = () => {
  showUserMenu.value = false
}

const handleLogout = async () => {
  showUserMenu.value = false
  await authStore.logout()
  router.push('/login')
}

const handleClickOutside = (event) => {
  if (!event.target.closest('.relative')) {
    showUserMenu.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  console.log('[Header] Utilisateur store:', authStore.user)
  console.log('[Header] userName computed:', authStore.userName)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.rotate-180 {
  transform: rotate(180deg);
}
</style>
