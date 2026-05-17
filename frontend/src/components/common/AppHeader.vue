<template>
  <header class="header glass sticky top-0 z-30">
    <div class="header-container">
      <!-- Menu mobile toggle -->
      <button @click="toggleMobileSidebar" class="mobile-menu-btn">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M3 12H21M3 6H21M3 18H21" stroke-linecap="round"/>
        </svg>
      </button>

      <!-- Page Title -->
      <div class="page-title-wrapper">
        <h1 class="page-title">{{ pageTitle }}</h1>
        <div class="title-decoration"></div>
      </div>

      <!-- Right Section -->
      <div class="header-actions">
        <!-- Crédits -->
        <div class="credits-badge">
          <div class="credits-icon">🔊</div>
          <div class="credits-info">
            <span class="credits-label">Crédits disponibles</span>
            <span class="credits-value">{{ creditsStore.credits }}</span>
          </div>
        </div>

        <!-- Notifications -->
        <div class="relative">
          <button
            @click="toggleNotifications"
            class="notification-btn"
            :class="{ 'has-notifications': notificationStore.unreadCount > 0 }"
          >
            <span class="notification-icon">🔔</span>
            <span
              v-if="notificationStore.unreadCount > 0"
              class="notification-badge"
            >
              {{ notificationStore.unreadCount > 9 ? '9+' : notificationStore.unreadCount }}
            </span>
          </button>

          <!-- Notifications Dropdown -->
          <transition name="dropdown">
            <div
              v-if="showNotifications"
              class="notifications-dropdown"
            >
              <div class="dropdown-header">
                <div class="flex items-center gap-2">
                  <span class="text-xl">🔔</span>
                  <span class="font-semibold text-white">Notifications</span>
                </div>
                <button
                  v-if="notificationStore.unreadCount > 0"
                  @click="markAllAsRead"
                  class="mark-read-btn"
                >
                  Tout lire
                </button>
              </div>

              <div class="notifications-list">
                <div
                  v-for="notif in notifications"
                  :key="notif.id"
                  class="notification-item"
                  :class="{ unread: !notif.read }"
                  @click="openNotification(notif)"
                >
                  <div class="notification-icon-wrapper">
                    <span class="text-xl">{{ getNotificationIcon(notif.type) }}</span>
                  </div>
                  <div class="notification-content">
                    <p class="notification-title">{{ notif.title }}</p>
                    <p class="notification-message">{{ notif.message }}</p>
                    <p class="notification-time">{{ formatNotificationDate(notif.created_at) }}</p>
                  </div>
                  <button
                    @click.stop="deleteNotification(notif.id)"
                    class="notification-delete"
                  >
                    ✕
                  </button>
                </div>

                <div v-if="notifications.length === 0" class="empty-notifications">
                  <span class="text-4xl mb-2">📭</span>
                  <p>Aucune notification</p>
                  <p class="text-xs mt-1">Vos notifications apparaîtront ici</p>
                </div>
              </div>
            </div>
          </transition>
        </div>

        <!-- User Menu -->
        <div class="relative">
          <button
            @click="showUserMenu = !showUserMenu"
            class="user-menu-btn"
          >
            <div class="user-avatar">
              {{ userInitials || '?' }}
            </div>
            <span class="user-name">{{ displayName }}</span>
            <svg
              class="dropdown-arrow"
              :class="{ 'rotate-180': showUserMenu }"
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <path d="M6 9l6 6 6-6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>

          <!-- User Dropdown -->
          <transition name="dropdown">
            <div v-if="showUserMenu" class="user-dropdown">
              <div class="user-info">
                <div class="user-avatar-large">
                  {{ userInitials || '?' }}
                </div>
                <div>
                  <p class="user-name-large">{{ displayName }}</p>
                  <p class="user-email">{{ userEmail }}</p>
                </div>
              </div>

              <div class="dropdown-divider"></div>

              <router-link
                to="/dashboard/profile"
                class="dropdown-item"
                @click="showUserMenu = false"
              >
                <span class="dropdown-icon">👤</span>
                <span>Mon profil</span>
              </router-link>

              <router-link
                to="/dashboard/settings"
                class="dropdown-item"
                @click="showUserMenu = false"
              >
                <span class="dropdown-icon">⚙️</span>
                <span>Paramètres</span>
              </router-link>

              <router-link
                to="/dashboard/billing"
                class="dropdown-item"
                @click="showUserMenu = false"
              >
                <span class="dropdown-icon">💰</span>
                <span>Facturation</span>
              </router-link>

              <div class="dropdown-divider"></div>

              <button @click="handleLogout" class="dropdown-item logout">
                <span class="dropdown-icon">🚪</span>
                <span>Déconnexion</span>
              </button>
            </div>
          </transition>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { useCreditsStore } from '../../stores/credits'
import { useNotificationStore } from '../../stores/notification'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const creditsStore = useCreditsStore()
const notificationStore = useNotificationStore()

// États
const showUserMenu = ref(false)
const showNotifications = ref(false)

// Données utilisateur
const displayName = computed(() => {
  if (authStore.user?.name) return authStore.user.name
  if (authStore.user?.first_name) return `${authStore.user.first_name} ${authStore.user.last_name || ''}`.trim()
  return userEmail.value?.split('@')[0] || 'Utilisateur'
})

const userName = computed(() => {
  if (authStore.user?.name) return authStore.user.name
  if (authStore.user?.first_name) return `${authStore.user.first_name} ${authStore.user.last_name || ''}`.trim()
  return null
})

const userEmail = computed(() => authStore.user?.email || '')
const userInitials = computed(() => {
  const name = userName.value || displayName.value
  if (name && name !== 'Utilisateur') {
    const parts = name.split(' ')
    if (parts.length >= 2) {
      return (parts[0][0] + parts[1][0]).toUpperCase()
    }
    return name.substring(0, 2).toUpperCase()
  }
  return userEmail.value ? userEmail.value[0].toUpperCase() : '?'
})

// Notifications
const notifications = computed(() => notificationStore.notifications.slice(0, 10))

// Titre de la page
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

// Formater la date de notification
const formatNotificationDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  const now = new Date()
  const diffInSeconds = Math.floor((now - d) / 1000)
  const diffInMinutes = Math.floor(diffInSeconds / 60)
  const diffInHours = Math.floor(diffInMinutes / 60)
  const diffInDays = Math.floor(diffInHours / 24)

  if (diffInSeconds < 60) return 'À l\'instant'
  if (diffInMinutes < 60) return `Il y a ${diffInMinutes} min`
  if (diffInHours < 24) return `Il y a ${diffInHours} h`
  if (diffInDays < 7) return `Il y a ${diffInDays} j`
  return d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' })
}

// Icône selon le type de notification
const getNotificationIcon = (type) => {
  const icons = {
    success: '✅',
    error: '❌',
    warning: '⚠️',
    info: 'ℹ️'
  }
  return icons[type] || '📢'
}

// Méthodes
const toggleMobileSidebar = () => {
  window.dispatchEvent(new CustomEvent('toggle-sidebar', { detail: true }))
}

const toggleNotifications = () => {
  showNotifications.value = !showNotifications.value
  showUserMenu.value = false
}

const markAllAsRead = () => {
  notificationStore.markAllAsRead()
}

const deleteNotification = (id) => {
  notificationStore.deleteNotification(id)
}

const openNotification = (notif) => {
  if (!notif.read) {
    notificationStore.markAsRead(notif.id)
  }

  if (notif.result_url) {
    window.open(notif.result_url, '_blank')
  } else if (notif.action === 'recharge') {
    router.push('/dashboard/billing')
  }

  showNotifications.value = false
}

const handleLogout = async () => {
  showUserMenu.value = false
  await authStore.logout()
  router.push('/login')
}

// Fermer les menus au clic en dehors
const handleClickOutside = (event) => {
  if (!event.target.closest('.relative')) {
    showUserMenu.value = false
    showNotifications.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  notificationStore.fetchNotifications()
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
/* Header base */
.header {
  position: sticky;
  top: 0;
  z-index: 30;
  background: rgba(20, 20, 30, 0.9);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.header-container {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  gap: 16px;
}

/* Mobile menu button */
.mobile-menu-btn {
  display: none;
  width: 40px;
  height: 40px;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #a1a1aa;
  cursor: pointer;
  transition: all 0.3s ease;
}

.mobile-menu-btn:hover {
  background: rgba(59, 130, 246, 0.2);
  color: white;
  border-color: rgba(59, 130, 246, 0.3);
}

/* Page Title */
.page-title-wrapper {
  position: relative;
}

.page-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: white;
  background: linear-gradient(135deg, #ffffff, #a1a1aa);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.title-decoration {
  position: absolute;
  bottom: -4px;
  left: 0;
  width: 40px;
  height: 2px;
  background: linear-gradient(90deg, #3b82f6, #8b5cf6);
  border-radius: 2px;
}

/* Header actions */
.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

/* Credits Badge */
.credits-badge {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 14px;
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid rgba(34, 197, 94, 0.2);
  border-radius: 40px;
  transition: all 0.3s ease;
}

.credits-badge:hover {
  background: rgba(34, 197, 94, 0.15);
  border-color: rgba(34, 197, 94, 0.3);
}

.credits-icon {
  font-size: 16px;
}

.credits-info {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.credits-label {
  font-size: 10px;
  color: #a1a1aa;
}

.credits-value {
  font-size: 16px;
  font-weight: 700;
  color: #22c55e;
}

/* Notification Button */
.notification-btn {
  position: relative;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.notification-btn:hover {
  background: rgba(59, 130, 246, 0.2);
  border-color: rgba(59, 130, 246, 0.3);
}

.notification-btn.has-notifications {
  background: rgba(59, 130, 246, 0.15);
  border-color: rgba(59, 130, 246, 0.3);
}

.notification-icon {
  font-size: 20px;
}

.notification-badge {
  position: absolute;
  top: -6px;
  right: -6px;
  min-width: 20px;
  height: 20px;
  background: #ef4444;
  color: white;
  font-size: 11px;
  font-weight: 600;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 5px;
}

/* Notifications Dropdown */
.notifications-dropdown {
  position: absolute;
  right: 0;
  top: 100%;
  margin-top: 8px;
  width: 360px;
  background: #1a1a2e;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  z-index: 50;
}

.dropdown-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.mark-read-btn {
  font-size: 12px;
  color: #3b82f6;
  background: none;
  border: none;
  cursor: pointer;
  transition: opacity 0.3s;
}

.mark-read-btn:hover {
  opacity: 0.8;
}

.notifications-list {
  max-height: 400px;
  overflow-y: auto;
}

.notifications-list::-webkit-scrollbar {
  width: 4px;
}

.notifications-list::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
}

.notifications-list::-webkit-scrollbar-thumb {
  background: rgba(59, 130, 246, 0.5);
  border-radius: 4px;
}

.notification-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 16px;
  cursor: pointer;
  transition: all 0.3s ease;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.notification-item:hover {
  background: rgba(255, 255, 255, 0.05);
}

.notification-item.unread {
  background: rgba(59, 130, 246, 0.1);
}

.notification-icon-wrapper {
  flex-shrink: 0;
}

.notification-content {
  flex: 1;
}

.notification-title {
  font-size: 13px;
  font-weight: 600;
  color: white;
  margin-bottom: 2px;
}

.notification-message {
  font-size: 12px;
  color: #a1a1aa;
  margin-bottom: 4px;
}

.notification-time {
  font-size: 10px;
  color: #52525b;
}

.notification-delete {
  opacity: 0;
  background: none;
  border: none;
  color: #a1a1aa;
  cursor: pointer;
  transition: all 0.3s ease;
  padding: 4px;
}

.notification-item:hover .notification-delete {
  opacity: 1;
}

.notification-delete:hover {
  color: #ef4444;
}

.empty-notifications {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  text-align: center;
  color: #a1a1aa;
}

/* User Menu Button */
.user-menu-btn {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 40px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.user-menu-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
}

.user-avatar {
  width: 34px;
  height: 34px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 700;
  font-size: 14px;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: white;
}

.dropdown-arrow {
  transition: transform 0.3s ease;
  color: #a1a1aa;
}

.rotate-180 {
  transform: rotate(180deg);
}

/* User Dropdown */
.user-dropdown {
  position: absolute;
  right: 0;
  top: 100%;
  margin-top: 8px;
  width: 280px;
  background: #1a1a2e;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  overflow: hidden;
  z-index: 50;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.user-avatar-large {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 700;
  font-size: 18px;
}

.user-name-large {
  font-size: 14px;
  font-weight: 600;
  color: white;
}

.user-email {
  font-size: 12px;
  color: #a1a1aa;
}

.dropdown-divider {
  height: 1px;
  background: rgba(255, 255, 255, 0.1);
  margin: 8px 0;
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  color: #a1a1aa;
  text-decoration: none;
  transition: all 0.3s ease;
  cursor: pointer;
  width: 100%;
  background: none;
  border: none;
}

.dropdown-item:hover {
  background: rgba(255, 255, 255, 0.05);
  color: white;
}

.dropdown-icon {
  font-size: 18px;
}

.dropdown-item.logout {
  color: #ef4444;
}

.dropdown-item.logout:hover {
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
}

/* Dropdown animation */
.dropdown-enter-active,
.dropdown-leave-active {
  transition: all 0.2s ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Responsive */
@media (max-width: 768px) {
  .mobile-menu-btn {
    display: flex;
  }

  .page-title {
    font-size: 1.2rem;
  }

  .user-name {
    display: none;
  }

  .user-menu-btn {
    padding: 6px;
  }

  .credits-label {
    display: none;
  }

  .credits-badge {
    padding: 6px 10px;
  }

  .notifications-dropdown {
    width: 320px;
    right: -60px;
  }
}
</style>
