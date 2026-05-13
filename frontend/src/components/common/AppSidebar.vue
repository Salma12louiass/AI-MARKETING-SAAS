<template>
  <aside
    :class="[
      'fixed left-0 top-0 z-30 h-screen bg-white dark:bg-dark-200 border-r border-gray-200 dark:border-dark-300 transition-all duration-300',
      isOpen ? 'w-64' : 'w-20'
    ]"
  >
    <div class="flex flex-col h-full">
      <!-- Logo -->
      <div class="flex items-center justify-between h-16 px-4 border-b border-gray-200 dark:border-dark-300">
        <div v-if="isOpen" class="flex items-center space-x-2">
          <div class="w-8 h-8 gradient-bg rounded-lg"></div>
          <span class="font-bold text-lg text-gradient">Brandkit</span>
        </div>
        <div v-else class="flex justify-center w-full">
          <div class="w-8 h-8 gradient-bg rounded-lg"></div>
        </div>
        <button
          @click="toggleSidebar"
          class="p-1 rounded-lg hover:bg-gray-100 dark:hover:bg-dark-300 transition"
        >
          <span class="text-xl">{{ isOpen ? '◀' : '▶' }}</span>
        </button>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 px-3 py-6 space-y-1">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="flex items-center space-x-3 px-3 py-3 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-dark-300 transition-colors group"
          active-class="gradient-bg text-white"
          :title="!isOpen ? item.name : ''"
        >
          <span class="text-xl min-w-[28px] text-center">{{ item.icon }}</span>
          <span v-if="isOpen" class="transition-opacity">{{ item.name }}</span>
          <span v-else class="absolute left-20 bg-gray-900 text-white text-sm px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none z-50">
            {{ item.name }}
          </span>
        </router-link>
      </nav>

      <!-- Footer crédits -->
      <div class="p-3 border-t border-gray-200 dark:border-dark-300">
        <div v-if="isOpen" class="bg-primary-50 dark:bg-primary-900/20 rounded-lg p-3">
          <div class="flex items-center justify-between mb-2">
            <span class="text-xs font-medium">Crédits IA</span>
            <span class="text-xs font-bold text-primary-600">145/500</span>
          </div>
          <div class="w-full bg-gray-200 rounded-full h-1.5">
            <div class="gradient-bg h-1.5 rounded-full" style="width: 29%"></div>
          </div>
          <button class="mt-2 w-full text-xs text-primary-600 hover:text-primary-700 font-medium">
            Recharger
          </button>
        </div>
        <div v-else class="flex justify-center">
          <div class="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center">
            <span class="text-primary-600 text-xs font-bold">145</span>
          </div>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const isOpen = ref(true)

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

const toggleSidebar = () => {
  isOpen.value = !isOpen.value
  localStorage.setItem('sidebar_open', isOpen.value)
}

// Écouter l'événement du header mobile
const handleToggleSidebar = (event) => {
  isOpen.value = event.detail
}

onMounted(() => {
  const saved = localStorage.getItem('sidebar_open')
  if (saved !== null) {
    isOpen.value = saved === 'true'
  }
  window.addEventListener('toggle-sidebar', handleToggleSidebar)
})

onUnmounted(() => {
  window.removeEventListener('toggle-sidebar', handleToggleSidebar)
})
</script>
