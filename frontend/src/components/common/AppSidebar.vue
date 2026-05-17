<template>
  <aside
    :class="[
      'sidebar glass',
      isOpen ? 'sidebar-open' : 'sidebar-closed'
    ]"
  >
    <div class="flex flex-col h-full">
      <!-- Logo Section -->
      <div class="logo-section">
        <div v-if="isOpen" class="logo-container">
          <div class="logo-icon-wrapper">
            <svg width="28" height="28" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M16 2L2 9L16 16L30 9L16 2Z" stroke="url(#sidebar-gradient)" stroke-width="2" fill="none"/>
              <path d="M2 16L16 23L30 16" stroke="url(#sidebar-gradient)" stroke-width="2" fill="none"/>
              <path d="M2 23L16 30L30 23" stroke="url(#sidebar-gradient)" stroke-width="2" fill="none"/>
              <defs>
                <linearGradient id="sidebar-gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stop-color="#3b82f6"/>
                  <stop offset="100%" stop-color="#8b5cf6"/>
                </linearGradient>
              </defs>
            </svg>
          </div>
          <span class="logo-text">
            Brand<span class="highlight">Kit</span>
          </span>
        </div>
        <div v-else class="logo-icon-small">
          <div class="logo-icon-wrapper-small">
            <svg width="24" height="24" viewBox="0 0 32 32" fill="none">
              <path d="M16 2L2 9L16 16L30 9L16 2Z" stroke="url(#sidebar-gradient)" stroke-width="2" fill="none"/>
              <path d="M2 16L16 23L30 16" stroke="url(#sidebar-gradient)" stroke-width="2" fill="none"/>
            </svg>
          </div>
        </div>
        <button
          @click="toggleSidebar"
          class="toggle-btn"
          :class="{ 'toggle-btn-closed': !isOpen }"
        >
          <svg class="toggle-icon" :class="{ 'rotate-180': !isOpen }" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path>
          </svg>
        </button>
      </div>

      <!-- Navigation -->
      <nav class="nav-container">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="nav-item group"
          active-class="active"
          :title="!isOpen ? item.name : ''"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span v-if="isOpen" class="nav-text">{{ item.name }}</span>
          <span v-else class="nav-tooltip">
            {{ item.name }}
          </span>
        </router-link>
      </nav>

      <!-- Footer Credits -->
      <div class="credits-section">
        <div v-if="isOpen" class="credits-card">
          <div class="credits-header">
            <div class="credits-icon">⚡</div>
            <div>
              <p class="credits-label">Crédits IA</p>
              <p class="credits-value">{{ creditsStore.credits }} / {{ maxCredits }}</p>
            </div>
          </div>
          <div class="credits-bar">
            <div
              class="credits-progress"
              :style="{ width: creditPercentage + '%' }"
            ></div>
          </div>
          <button
            @click="router.push('/dashboard/billing')"
            class="credits-btn"
          >
            Recharger
          </button>
        </div>
        <div v-else class="credits-mini">
          <div
            class="credits-mini-circle"
            :class="{ 'credits-low': creditsStore.credits < 100 }"
            @click="router.push('/dashboard/billing')"
          >
            <span class="credits-mini-value">{{ creditsStore.credits }}</span>
          </div>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useCreditsStore } from '../stores/credits'

const router = useRouter()
const creditsStore = useCreditsStore()

const isOpen = ref(true)
const maxCredits = ref(500)

const creditPercentage = computed(() => {
  return (creditsStore.credits / maxCredits.value) * 100
})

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
  creditsStore.fetchCredits()
})

onUnmounted(() => {
  window.removeEventListener('toggle-sidebar', handleToggleSidebar)
})
</script>

<style scoped>
/* Sidebar base */
.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 30;
  height: 100vh;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border-right: 1px solid rgba(255, 255, 255, 0.1);
}

.glass {
  background: rgba(20, 20, 30, 0.95);
  backdrop-filter: blur(20px);
}

.sidebar-open {
  width: 280px;
}

.sidebar-closed {
  width: 80px;
}

/* Logo Section */
.logo-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 72px;
  padding: 0 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.logo-container {
  display: flex;
  align-items: center;
  gap: 10px;
}

.logo-icon-wrapper {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(139, 92, 246, 0.2));
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-icon-small {
  display: flex;
  justify-content: center;
  width: 100%;
}

.logo-icon-wrapper-small {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(139, 92, 246, 0.2));
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-text {
  font-size: 22px;
  font-weight: 700;
  color: white;
}

.logo-text .highlight {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

/* Toggle Button */
.toggle-btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #a1a1aa;
  cursor: pointer;
  transition: all 0.3s ease;
}

.toggle-btn:hover {
  background: rgba(59, 130, 246, 0.2);
  color: white;
  border-color: rgba(59, 130, 246, 0.3);
}

.toggle-icon {
  width: 16px;
  height: 16px;
  transition: transform 0.3s ease;
}

.rotate-180 {
  transform: rotate(180deg);
}

/* Navigation */
.nav-container {
  flex: 1;
  padding: 24px 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  overflow-y: auto;
}

.nav-container::-webkit-scrollbar {
  width: 4px;
}

.nav-container::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 4px;
}

.nav-container::-webkit-scrollbar-thumb {
  background: rgba(59, 130, 246, 0.5);
  border-radius: 4px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 12px;
  color: #a1a1aa;
  transition: all 0.3s ease;
  position: relative;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.05);
  color: white;
}

.nav-item.active {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.15), rgba(139, 92, 246, 0.15));
  color: white;
  border-left: 3px solid #3b82f6;
}

.nav-icon {
  font-size: 22px;
  min-width: 32px;
  text-align: center;
}

.nav-text {
  font-size: 15px;
  font-weight: 500;
  white-space: nowrap;
}

/* Tooltip */
.nav-tooltip {
  position: absolute;
  left: 100%;
  top: 50%;
  transform: translateY(-50%);
  margin-left: 12px;
  padding: 6px 12px;
  background: #1a1a2e;
  color: white;
  font-size: 13px;
  font-weight: 500;
  border-radius: 8px;
  white-space: nowrap;
  opacity: 0;
  visibility: hidden;
  pointer-events: none;
  transition: all 0.3s ease;
  z-index: 50;
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.3);
}

.nav-item:hover .nav-tooltip {
  opacity: 1;
  visibility: visible;
}

/* Credits Section */
.credits-section {
  padding: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.credits-card {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(139, 92, 246, 0.1));
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 16px;
  padding: 16px;
}

.credits-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.credits-icon {
  width: 36px;
  height: 36px;
  background: rgba(59, 130, 246, 0.2);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
}

.credits-label {
  font-size: 11px;
  color: #a1a1aa;
  margin-bottom: 2px;
}

.credits-value {
  font-size: 16px;
  font-weight: 700;
  color: white;
}

.credits-bar {
  width: 100%;
  height: 6px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
  overflow: hidden;
  margin-bottom: 12px;
}

.credits-progress {
  height: 100%;
  background: linear-gradient(90deg, #3b82f6, #8b5cf6);
  border-radius: 3px;
  transition: width 0.3s ease;
}

.credits-btn {
  width: 100%;
  padding: 8px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: white;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.credits-btn:hover {
  background: rgba(59, 130, 246, 0.3);
  border-color: rgba(59, 130, 246, 0.5);
}

/* Credits Mini (mode fermé) */
.credits-mini {
  display: flex;
  justify-content: center;
}

.credits-mini-circle {
  width: 44px;
  height: 44px;
  background: rgba(59, 130, 246, 0.15);
  border: 1px solid rgba(59, 130, 246, 0.3);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.credits-mini-circle:hover {
  background: rgba(59, 130, 246, 0.3);
  transform: scale(1.05);
}

.credits-mini-circle.credits-low {
  border-color: rgba(239, 68, 68, 0.5);
  background: rgba(239, 68, 68, 0.15);
}

.credits-mini-value {
  font-size: 14px;
  font-weight: 700;
  color: white;
}

/* Responsive */
@media (max-width: 768px) {
  .sidebar {
    transform: translateX(-100%);
  }

  .sidebar-open {
    transform: translateX(0);
    width: 280px;
  }
}
</style>
