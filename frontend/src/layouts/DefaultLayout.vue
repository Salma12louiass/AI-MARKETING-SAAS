<template>
  <div class="min-h-screen bg-gray-50 dark:bg-dark-100">
    <!-- Sidebar -->
    <aside :class="['fixed left-0 top-0 z-40 h-screen bg-white dark:bg-dark-200 border-r transition-all duration-300', isSidebarOpen ? 'w-64' : 'w-20']">
      <!-- Logo et bouton toggle -->
      <div class="flex items-center justify-between h-16 px-4 border-b border-gray-200 dark:border-dark-300">
        <div v-if="isSidebarOpen" class="flex items-center space-x-2">
          <div class="w-8 h-8 gradient-bg rounded-lg"></div>
          <span class="font-bold text-lg text-gradient">Brandkit</span>
        </div>
        <div v-else class="flex justify-center w-full">
          <div class="w-8 h-8 gradient-bg rounded-lg"></div>
        </div>
        <button @click="toggleSidebar" class="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-dark-300 transition-colors">
          <span class="text-xl">{{ isSidebarOpen ? '◀' : '▶' }}</span>
        </button>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 px-3 py-6 space-y-1 overflow-y-auto">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="flex items-center space-x-3 px-3 py-3 rounded-lg hover:bg-gray-100 dark:hover:bg-dark-300 transition-colors group"
          active-class="gradient-bg text-white"
        >
          <span class="text-xl min-w-[28px] text-center">{{ item.icon }}</span>
          <span v-if="isSidebarOpen" class="transition-opacity duration-200">{{ item.name }}</span>
          <div v-if="!isSidebarOpen" class="absolute left-full ml-2 px-2 py-1 bg-gray-900 text-white text-xs rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap z-50 pointer-events-none">
            {{ item.name }}
          </div>
        </router-link>
      </nav>

      <!-- Credits -->
      <div class="p-3 border-t border-gray-200 dark:border-dark-300">
        <div v-if="isSidebarOpen" class="bg-primary-50 dark:bg-primary-900/20 rounded-lg p-3">
          <div class="flex justify-between mb-2">
            <span class="text-xs font-medium text-gray-700 dark:text-gray-300">Crédits IA</span>
            <span class="text-xs font-bold text-primary-600 dark:text-primary-400">{{ creditsStore.credits }}/{{ maxCredits }}</span>
          </div>
          <div class="w-full bg-gray-200 dark:bg-dark-300 rounded-full h-1.5">
            <div class="gradient-bg h-1.5 rounded-full transition-all duration-300" :style="{ width: creditPercentage + '%' }"></div>
          </div>
          <button
            @click="router.push('/dashboard/billing')"
            class="mt-2 w-full text-xs text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300 font-medium transition-colors"
          >
            Recharger
          </button>
        </div>
        <div v-else class="flex justify-center">
          <div class="w-8 h-8 bg-primary-100 dark:bg-primary-900/20 rounded-full flex items-center justify-center">
            <span class="text-primary-600 dark:text-primary-400 text-xs font-bold">{{ creditsStore.credits }}</span>
          </div>
        </div>
      </div>
    </aside>

    <!-- Main content -->
    <div :class="['transition-all duration-300', isSidebarOpen ? 'lg:ml-64' : 'lg:ml-20']">
      <!-- Header -->
      <header class="bg-white dark:bg-dark-200 border-b border-gray-200 dark:border-dark-300 sticky top-0 z-30">
        <div class="flex items-center justify-between px-6 py-4">
          <h1 class="text-2xl font-semibold text-gray-800 dark:text-white">{{ pageTitle }}</h1>

          <div class="flex items-center space-x-4">
            <!-- Notifications -->
            <div class="relative">
              <button
                @click="toggleNotifications"
                class="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-dark-300 transition-colors"
              >
                <span class="text-2xl">🔔</span>
                <span class="absolute top-1 right-1 w-2.5 h-2.5 bg-red-500 rounded-full"></span>
              </button>
              <div
                v-if="showNotifications"
                class="absolute right-0 mt-2 w-80 bg-white dark:bg-dark-200 rounded-lg shadow-xl border border-gray-200 dark:border-dark-300 py-2 z-50"
              >
                <div class="px-4 py-2 border-b border-gray-200 dark:border-dark-300">
                  <p class="font-semibold text-gray-900 dark:text-white">Notifications</p>
                </div>
                <div class="max-h-96 overflow-y-auto">
                  <div
                    v-for="notif in notifications"
                    :key="notif.id"
                    class="px-4 py-3 hover:bg-gray-50 dark:hover:bg-dark-100 cursor-pointer transition-colors"
                  >
                    <p class="text-sm text-gray-700 dark:text-gray-300">{{ notif.message }}</p>
                    <p class="text-xs text-gray-500 mt-1">{{ notif.time }}</p>
                  </div>
                </div>
              </div>
            </div>

            <!-- USER MENU - Apparaît uniquement au clic sur le profil -->
            <div class="relative">
              <button
                @click="showUserMenu = !showUserMenu"
                class="flex items-center space-x-3 p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-dark-300 transition-all"
              >
                <div class="w-9 h-9 gradient-bg rounded-full flex items-center justify-center text-white font-semibold">
                  {{ userInitials || '?' }}
                </div>
                <span class="hidden md:inline font-medium text-gray-700 dark:text-gray-300">
                  {{ userName || userEmail?.split('@')[0] || 'Utilisateur' }}
                </span>
                <span class="text-sm text-gray-700 dark:text-gray-300 transition-transform duration-200" :class="{ 'rotate-180': showUserMenu }">▼</span>
              </button>

              <!-- DROPDOWN - Visible seulement quand showUserMenu = true -->
              <div
                v-if="showUserMenu"
                class="absolute right-0 mt-2 w-64 bg-white dark:bg-dark-200 rounded-lg shadow-xl border border-gray-200 dark:border-dark-300 py-2 z-50"
              >
                <div class="px-4 py-3 border-b border-gray-200 dark:border-dark-300">
                  <div class="flex items-center space-x-3">
                    <div class="w-10 h-10 gradient-bg rounded-full flex items-center justify-center text-white font-bold">
                      {{ userInitials || '?' }}
                    </div>
                    <div>
                      <p class="font-semibold text-gray-900 dark:text-white">
                        {{ userName || userEmail?.split('@')[0] || 'Utilisateur' }}
                      </p>
                      <p class="text-xs text-gray-500">{{ userEmail }}</p>
                    </div>
                  </div>
                </div>

                <router-link
                  to="/dashboard/profile"
                  class="flex items-center space-x-3 px-4 py-3 hover:bg-gray-50 dark:hover:bg-dark-100 transition-colors"
                  @click="showUserMenu = false"
                >
                  <span class="text-xl">👤</span>
                  <span class="text-gray-700 dark:text-gray-300">Mon profil</span>
                </router-link>

                <router-link
                  to="/dashboard/settings"
                  class="flex items-center space-x-3 px-4 py-3 hover:bg-gray-50 dark:hover:bg-dark-100 transition-colors"
                  @click="showUserMenu = false"
                >
                  <span class="text-xl">⚙️</span>
                  <span class="text-gray-700 dark:text-gray-300">Paramètres</span>
                </router-link>

                <router-link
                  to="/dashboard/billing"
                  class="flex items-center space-x-3 px-4 py-3 hover:bg-gray-50 dark:hover:bg-dark-100 transition-colors"
                  @click="showUserMenu = false"
                >
                  <span class="text-xl">💰</span>
                  <span class="text-gray-700 dark:text-gray-300">Facturation</span>
                </router-link>

                <hr class="my-2 border-gray-200 dark:border-dark-300">

                <button
                  @click="handleLogout"
                  class="flex items-center space-x-3 w-full text-left px-4 py-3 text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors"
                >
                  <span class="text-xl">🚪</span>
                  <span>Déconnexion</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </header>

      <main class="p-6">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useCreditsStore } from '../stores/credits'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const creditsStore = useCreditsStore()

// États du layout
const isSidebarOpen = ref(true)
const showUserMenu = ref(false)
const showNotifications = ref(false)

// Valeur maximale de crédits (à adapter selon le plan)
const maxCredits = ref(500)

// Données utilisateur depuis le store (sans valeurs par défaut)
const userName = computed(() => {
  if (authStore.user?.name) return authStore.user.name
  if (authStore.user?.first_name) return `${authStore.user.first_name} ${authStore.user.last_name || ''}`.trim()
  return null
})

const userEmail = computed(() => authStore.user?.email || '')
const userCredits = computed(() => creditsStore.credits)

// Calcul des initiales pour l'avatar
const userInitials = computed(() => {
  const name = userName.value
  if (name) {
    const parts = name.split(' ')
    if (parts.length >= 2) {
      return (parts[0][0] + parts[1][0]).toUpperCase()
    }
    return name.substring(0, 2).toUpperCase()
  }
  if (userEmail.value) {
    return userEmail.value[0].toUpperCase()
  }
  return '?'
})

// Pourcentage de crédits utilisés
const creditPercentage = computed(() => {
  if (maxCredits.value === 0) return 0
  const percentage = (userCredits.value / maxCredits.value) * 100
  return Math.min(percentage, 100)
})

// Titre de la page selon la route
const pageTitle = computed(() => {
  const titles = {
    dashboard: 'Tableau de bord',
    'image-generation': 'Génération d\'images IA',
    'video-generation': 'Génération de vidéos IA',
    'audio-generation': 'Voice-Gen Studio',
    'text-generation': 'Génération de texte IA',
    crm: 'Gestion CRM',
    branding: 'Branding Kit IA',
    billing: 'Facturation',
    settings: 'Paramètres',
    profile: 'Mon profil'
  }
  return titles[route.name] || 'Devosoft Brandkit'
})

// Éléments du menu latéral
const menuItems = [
  { path: '/dashboard', name: 'Tableau de bord', icon: '📊' },
  { path: '/dashboard/image-generation', name: 'Génération Image', icon: '🎨' },
  { path: '/dashboard/video-generation', name: 'Génération Vidéo', icon: '🎥' },
  { path: '/dashboard/audio-generation', name: 'Voice-Gen Studio', icon: '🎤' },
  { path: '/dashboard/text-generation', name: 'Génération Texte', icon: '📝' },
  { path: '/dashboard/crm', name: 'CRM', icon: '👥' },
  { path: '/dashboard/branding', name: 'Branding Kit', icon: '🎯' },
  { path: '/dashboard/billing', name: 'Facturation', icon: '💰' },
  { path: '/dashboard/settings', name: 'Paramètres', icon: '⚙️' },
]

// Notifications (à connecter avec l'API plus tard)
const notifications = ref([
  { id: 1, message: '🎨 Votre image a été générée avec succès', time: 'Il y a 5 minutes' },
  { id: 2, message: '🎥 Votre vidéo est prête', time: 'Il y a 1 heure' },
  { id: 3, message: '💰 100 crédits ont été ajoutés à votre compte', time: 'Il y a 2 heures' }
])

// Méthodes
const toggleSidebar = () => {
  isSidebarOpen.value = !isSidebarOpen.value
  localStorage.setItem('sidebar_open', isSidebarOpen.value)
}

const toggleNotifications = () => {
  showNotifications.value = !showNotifications.value
  if (showNotifications.value) {
    showUserMenu.value = false
  }
}

const handleLogout = async () => {
  showUserMenu.value = false
  await authStore.logout()
  router.push('/login')
}

// Fermer les menus au clic en dehors
const handleClickOutside = (event) => {
  const target = event.target
  const isRelative = target.closest('.relative')
  if (!isRelative) {
    showUserMenu.value = false
    showNotifications.value = false
  }
}

// Charger les crédits au montage
onMounted(async () => {
  // Récupérer la préférence d'ouverture du sidebar
  const saved = localStorage.getItem('sidebar_open')
  if (saved !== null) {
    isSidebarOpen.value = saved === 'true'
  }

  // Ajouter l'écouteur d'événements
  document.addEventListener('click', handleClickOutside)

  // Charger les crédits
  await creditsStore.fetchCredits()
  await creditsStore.fetchSubscription()

  console.log('[Layout] Utilisateur connecté:', authStore.user?.email)
  console.log('[Layout] Crédits disponibles:', creditsStore.credits)
})

// Nettoyer les écouteurs
onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})

// Surveiller les changements de crédits
watch(() => creditsStore.credits, (newCredits) => {
  console.log('[Layout] Crédits mis à jour:', newCredits)
})
</script>

<style scoped>
/* Animation pour la rotation de la flèche */
.rotate-180 {
  transform: rotate(180deg);
}

.transition-transform {
  transition-property: transform;
  transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
  transition-duration: 200ms;
}

/* Scrollbar personnalisée pour la navigation */
nav::-webkit-scrollbar {
  width: 4px;
}

nav::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

nav::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 4px;
}

nav::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

/* Dark mode scrollbar */
.dark nav::-webkit-scrollbar-track {
  background: #1e1e2f;
}

.dark nav::-webkit-scrollbar-thumb {
  background: #3d3d4f;
}

.dark nav::-webkit-scrollbar-thumb:hover {
  background: #4a4a5f;
}
</style>
