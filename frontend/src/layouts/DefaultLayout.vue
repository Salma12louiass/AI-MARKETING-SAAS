<template>
  <div class="min-h-screen bg-dark-100">
    <!-- Sidebar -->
    <aside
      :class="[
        'fixed left-0 top-0 z-40 h-screen transition-all duration-300',
        isSidebarOpen ? 'w-64' : 'w-20'
      ]"
    >
      <!-- Glassmorphism effect on sidebar -->
      <div class="glass h-full rounded-r-2xl flex flex-col">
        <!-- Logo et bouton toggle -->
        <div class="flex items-center justify-between h-20 px-4 border-b border-white/10">
          <div v-if="isSidebarOpen" class="flex items-center gap-3">
            <div class="w-10 h-10 rounded-xl gradient-bg flex items-center justify-center">
              <svg width="24" height="24" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M16 2L2 9L16 16L30 9L16 2Z" stroke="white" stroke-width="2" fill="none"/>
                <path d="M2 16L16 23L30 16" stroke="white" stroke-width="2" fill="none"/>
                <path d="M2 23L16 30L30 23" stroke="white" stroke-width="2" fill="none"/>
              </svg>
            </div>
            <span class="text-xl font-bold">
              <span class="text-white">Brand</span>
              <span class="text-gradient">Kit</span>
            </span>
          </div>
          <div v-else class="flex justify-center w-full">
            <div class="w-10 h-10 rounded-xl gradient-bg flex items-center justify-center">
              <svg width="20" height="20" viewBox="0 0 32 32" fill="none">
                <path d="M16 2L2 9L16 16L30 9L16 2Z" stroke="white" stroke-width="2" fill="none"/>
                <path d="M2 16L16 23L30 16" stroke="white" stroke-width="2" fill="none"/>
              </svg>
            </div>
          </div>
          <button
            @click="toggleSidebar"
            class="w-8 h-8 rounded-lg bg-white/5 hover:bg-white/10 transition-all duration-300 flex items-center justify-center text-gray-400 hover:text-white"
          >
            <svg
              class="w-4 h-4 transition-transform duration-300"
              :class="{ 'rotate-180': !isSidebarOpen }"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path>
            </svg>
          </button>
        </div>

        <!-- Navigation -->
        <nav class="flex-1 px-3 py-6 space-y-1.5 overflow-y-auto">
          <router-link
            v-for="item in menuItems"
            :key="item.path"
            :to="item.path"
            class="nav-item flex items-center gap-3 px-3 py-3 rounded-xl transition-all duration-300 group relative"
            active-class="active"
          >
            <span class="text-2xl min-w-[32px] text-center">{{ item.icon }}</span>
            <span v-if="isSidebarOpen" class="font-medium transition-opacity duration-200">{{ item.name }}</span>

            <!-- Tooltip pour sidebar fermée -->
            <div
              v-if="!isSidebarOpen"
              class="absolute left-full ml-2 px-3 py-1.5 bg-dark-300 text-white text-sm rounded-lg opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap z-50 pointer-events-none shadow-lg border border-white/10"
            >
              {{ item.name }}
            </div>
          </router-link>
        </nav>

        <!-- Credits Section -->
        <div class="p-3 border-t border-white/10">
          <div v-if="isSidebarOpen" class="credit-card rounded-xl p-4">
            <div class="flex justify-between items-center mb-3">
              <div class="flex items-center gap-2">
                <div class="w-8 h-8 rounded-lg bg-white/10 flex items-center justify-center">
                  <span class="text-lg">⚡</span>
                </div>
                <div>
                  <p class="text-xs text-gray-400">Crédits IA</p>
                  <p class="text-sm font-bold text-white">{{ creditsStore.credits }} / {{ creditsStore.maxCredits }}</p>
                </div>
              </div>
              <span class="text-xs text-primary-400">{{ creditsStore.creditPercentage }}%</span>
            </div>
            <div class="w-full bg-white/10 rounded-full h-2 mb-3">
              <div
                class="h-2 rounded-full transition-all duration-500"
                :class="creditsStore.creditBarClass"
                :style="{ width: creditsStore.creditPercentage + '%' }"
              ></div>
            </div>
            <button
              @click="router.push('/dashboard/billing')"
              class="w-full py-2 text-sm font-medium rounded-lg bg-white/10 hover:bg-white/20 text-white transition-all duration-300"
            >
              Recharger
            </button>
          </div>
          <div v-else class="flex justify-center">
            <div
              class="w-12 h-12 rounded-xl bg-white/5 hover:bg-white/10 cursor-pointer transition-all duration-300 flex items-center justify-center group relative"
              @click="router.push('/dashboard/billing')"
            >
              <span class="text-primary-400 text-sm font-bold">{{ creditsStore.credits }}</span>
              <div class="absolute left-full ml-2 px-2 py-1 bg-dark-300 text-white text-xs rounded-lg opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap z-50 pointer-events-none">
                {{ creditsStore.credits }} crédits
              </div>
            </div>
          </div>
        </div>
      </div>
    </aside>

    <!-- Main content -->
    <div
      :class="[
        'transition-all duration-300',
        isSidebarOpen ? 'lg:pl-64' : 'lg:pl-20'
      ]"
    >
      <!-- Header -->
      <AppHeader />

      <!-- Main content area -->
      <main class="p-6">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useCreditsStore } from '../stores/credits'
import AppHeader from '../components/common/AppHeader.vue'

const router = useRouter()
const authStore = useAuthStore()
const creditsStore = useCreditsStore()

// États du layout
const isSidebarOpen = ref(true)
const isMobile = ref(false)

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

// Méthodes
const toggleSidebar = () => {
  if (!isMobile.value) {
    isSidebarOpen.value = !isSidebarOpen.value
    localStorage.setItem('sidebar_open', isSidebarOpen.value)
  }
}

// Détecter le mobile
const checkMobile = () => {
  isMobile.value = window.innerWidth < 768
  if (isMobile.value) {
    isSidebarOpen.value = false
  } else {
    const saved = localStorage.getItem('sidebar_open')
    if (saved !== null) {
      isSidebarOpen.value = saved === 'true'
    } else {
      isSidebarOpen.value = true
    }
  }
}

// Charger les crédits au montage
onMounted(async () => {
  checkMobile()
  window.addEventListener('resize', checkMobile)

  await creditsStore.fetchCredits()
  await creditsStore.fetchSubscription()

  console.log('[Layout] Utilisateur connecté:', authStore.user?.email)
  console.log('[Layout] Crédits disponibles:', creditsStore.credits)
  console.log('[Layout] Crédits max:', creditsStore.maxCredits)
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})
</script>

<style scoped>
/* Glassmorphism sidebar */
.glass {
  background: rgba(20, 20, 30, 0.95);
  backdrop-filter: blur(20px);
  border-right: 1px solid rgba(255, 255, 255, 0.1);
}

/* Navigation items */
.nav-item {
  color: #a1a1aa;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.nav-item:hover {
  color: white;
  background: rgba(255, 255, 255, 0.05);
}

.nav-item.active {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.15), rgba(139, 92, 246, 0.15));
  color: white;
  border-left: 3px solid #3b82f6;
}

/* Credit card */
.credit-card {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(139, 92, 246, 0.1));
  border: 1px solid rgba(255, 255, 255, 0.05);
}

/* Scrollbar personnalisée pour la navigation */
nav::-webkit-scrollbar {
  width: 4px;
}

nav::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 4px;
}

nav::-webkit-scrollbar-thumb {
  background: rgba(59, 130, 246, 0.5);
  border-radius: 4px;
}

nav::-webkit-scrollbar-thumb:hover {
  background: rgba(59, 130, 246, 0.8);
}

/* Page transition */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Responsive */
@media (max-width: 768px) {
  .glass {
    transform: translateX(-100%);
  }

  .glass.open {
    transform: translateX(0);
  }

  .lg\:pl-64 {
    padding-left: 0;
  }

  .lg\:pl-20 {
    padding-left: 0;
  }
}
</style>
