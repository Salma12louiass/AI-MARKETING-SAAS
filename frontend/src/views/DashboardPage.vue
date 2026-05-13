<template>
  <div class="space-y-6">
    <!-- Loading State -->
    <div v-if="isLoading" class="flex items-center justify-center h-64">
      <div class="text-center">
        <div class="w-16 h-16 border-4 border-primary-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
        <p class="text-gray-500">Chargement des données...</p>
      </div>
    </div>

    <!-- Content -->
    <div v-else>
      <!-- Welcome Banner -->
      <div class="gradient-bg rounded-2xl p-8 text-white">
        <h1 class="text-3xl font-bold mb-2">Bienvenue, {{ userStats.name }}! 👋</h1>
        <p class="text-white/90">Voici votre tableau de bord marketing IA</p>
        <div class="mt-4 flex flex-wrap gap-4">
          <div class="bg-white/20 rounded-lg px-4 py-2">
            <span class="text-sm">📧 {{ userStats.email }}</span>
          </div>
          <div v-if="userStats.company" class="bg-white/20 rounded-lg px-4 py-2">
            <span class="text-sm">🏢 {{ userStats.company }}</span>
          </div>
          <div class="bg-white/20 rounded-lg px-4 py-2">
            <span class="text-sm">💰 Membre depuis {{ userStats.joinedDate }}</span>
          </div>
        </div>
      </div>

      <!-- Stats Grid -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div v-for="stat in dashboardStats" :key="stat.title" class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm hover:shadow-md transition-shadow">
          <div class="flex items-center justify-between mb-4">
            <span class="text-3xl">{{ stat.icon }}</span>
            <span v-if="stat.trend" class="text-sm font-semibold" :class="stat.trend > 0 ? 'text-green-500' : 'text-red-500'">
              {{ stat.trend > 0 ? '+' : '' }}{{ stat.trend }}%
            </span>
          </div>
          <h3 class="text-gray-600 dark:text-gray-400 text-sm mb-1">{{ stat.title }}</h3>
          <p class="text-2xl font-bold text-gray-900 dark:text-white">{{ stat.value }}</p>
        </div>
      </div>

      <!-- Charts Section -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
          <h3 class="text-lg font-semibold mb-4">Utilisation des crédits (7 derniers jours)</h3>
          <div class="space-y-3">
            <div v-for="day in usageData" :key="day.date" class="flex items-center justify-between">
              <span class="text-sm">{{ day.date }}</span>
              <div class="flex-1 mx-4">
                <div class="h-2 bg-gray-200 dark:bg-dark-300 rounded-full overflow-hidden">
                  <div class="h-full bg-primary-600 rounded-full" :style="{ width: (day.credits / maxCredits) * 100 + '%' }"></div>
                </div>
              </div>
              <span class="text-sm font-medium">{{ day.credits }} crédits</span>
            </div>
          </div>
        </div>

        <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
          <h3 class="text-lg font-semibold mb-4">Performances des campagnes</h3>
          <div class="space-y-4">
            <div v-for="campaign in campaignPerformance" :key="campaign.name" class="flex items-center justify-between">
              <div>
                <p class="font-medium">{{ campaign.name }}</p>
                <p class="text-sm text-gray-500">{{ campaign.type }}</p>
              </div>
              <div class="text-right">
                <p class="font-bold text-primary-600">{{ campaign.performance }}%</p>
                <div class="w-24 h-1 bg-gray-200 dark:bg-dark-300 rounded-full overflow-hidden mt-1">
                  <div class="h-full bg-secondary-500 rounded-full" :style="{ width: campaign.performance + '%' }"></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Recent Activity -->
      <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
        <div class="flex justify-between items-center mb-4">
          <h3 class="text-lg font-semibold">Activités récentes</h3>
          <button @click="loadMoreActivities" class="text-sm text-primary-600 hover:text-primary-700">Voir plus</button>
        </div>
        <div v-if="recentActivities.length === 0" class="text-center py-8 text-gray-500">
          Aucune activité récente
        </div>
        <div v-else class="space-y-4">
          <div v-for="activity in recentActivities" :key="activity.id" class="flex items-center justify-between p-4 bg-gray-50 dark:bg-dark-100 rounded-xl">
            <div class="flex items-center space-x-4">
              <div class="w-10 h-10 rounded-full bg-gray-200 dark:bg-dark-300 flex items-center justify-center">
                <span class="text-xl">{{ getActivityIcon(activity.type) }}</span>
              </div>
              <div>
                <p class="font-medium text-gray-900 dark:text-white">{{ activity.description }}</p>
                <p class="text-sm text-gray-500">{{ formatDate(activity.created_at) }}</p>
              </div>
            </div>
            <div class="text-right">
              <p class="font-medium text-primary-600">{{ activity.credits > 0 ? `-${activity.credits} crédits` : 'Gratuit' }}</p>
              <p class="text-xs text-green-500">{{ activity.status }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Credit Alert -->
      <div v-if="creditAlert.show" class="bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded-2xl p-6">
        <div class="flex items-center justify-between flex-wrap gap-4">
          <div class="flex items-center space-x-4">
            <span class="text-3xl">⚠️</span>
            <div>
              <h3 class="font-semibold text-gray-900 dark:text-white">{{ creditAlert.title }}</h3>
              <p class="text-sm text-gray-600 dark:text-gray-400">{{ creditAlert.message }}</p>
            </div>
          </div>
          <button @click="router.push('/dashboard/billing')" class="px-6 py-2 gradient-bg text-white rounded-lg hover:shadow-lg transition">
            Recharger maintenant
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useCreditsStore } from '../stores/credits'
import dashboardService from '../services/dashboardService'
import userService from '../services/userService'

const router = useRouter()
const authStore = useAuthStore()
const creditsStore = useCreditsStore()

// États
const isLoading = ref(true)
const dashboardStats = ref([])
const usageData = ref([])
const campaignPerformance = ref([])
const recentActivities = ref([])
const userStats = ref({
  name: '',
  email: '',
  company: '',
  joinedDate: ''
})

const maxCredits = ref(500)

// Alerte crédits
const creditAlert = computed(() => {
  const credits = creditsStore.credits
  if (credits <= 0) {
    return {
      show: true,
      title: 'Plus de crédits !',
      message: 'Vous avez épuisé tous vos crédits. Rechargez pour continuer à générer du contenu.'
    }
  } else if (credits < 50) {
    return {
      show: true,
      title: 'Crédits faibles',
      message: `Il vous reste ${credits} crédits. Pensez à recharger bientôt.`
    }
  }
  return { show: false }
})

// Formatter la date
const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  const now = new Date()
  const diff = Math.floor((now - d) / 1000 / 60)

  if (diff < 1) return 'À l\'instant'
  if (diff < 60) return `Il y a ${diff} minutes`
  if (diff < 1440) return `Il y a ${Math.floor(diff / 60)} heures`
  return `Il y a ${Math.floor(diff / 1440)} jours`
}

// Icône selon le type d'activité
const getActivityIcon = (type) => {
  const icons = {
    image: '🎨',
    video: '🎥',
    voice: '🎤',
    text: '📝',
    login: '🔐',
    purchase: '💰'
  }
  return icons[type] || '📊'
}

// Charger les données
const loadDashboardData = async () => {
  isLoading.value = true
  try {
    // Statistiques utilisateur
    userStats.value = {
      name: authStore.user?.name || authStore.user?.email?.split('@')[0] || 'Utilisateur',
      email: authStore.user?.email || '',
      company: authStore.user?.company || '',
      joinedDate: new Date(authStore.user?.created_at).toLocaleDateString('fr-FR')
    }

    // Dashboard stats
    const dashboardResponse = await dashboardService.getStats()
    dashboardStats.value = [
      { title: 'Crédits utilisés', value: dashboardResponse.credits_used || 0, icon: '⚡', trend: dashboardResponse.credits_trend || 12 },
      { title: 'Créations IA', value: dashboardResponse.total_generations || 0, icon: '🎨', trend: dashboardResponse.generations_trend || 23 },
      { title: 'Campagnes actives', value: dashboardResponse.active_campaigns || 0, icon: '📊', trend: dashboardResponse.campaigns_trend || 5 },
      { title: 'ROI estimé', value: `${dashboardResponse.roi || 0}%`, icon: '💰', trend: dashboardResponse.roi_trend || 67 }
    ]

    // Graphique d'utilisation
    const chartResponse = await dashboardService.getUsageChart(7)
    usageData.value = chartResponse.data || []

    // Performance campagnes
    const campaignResponse = await dashboardService.getCampaignPerformance()
    campaignPerformance.value = campaignResponse.data || []

    // Activités récentes
    const activitiesResponse = await dashboardService.getRecentActivities(5)
    recentActivities.value = activitiesResponse.data || []

  } catch (error) {
    console.error('Erreur chargement dashboard:', error)
  } finally {
    isLoading.value = false
  }
}

const loadMoreActivities = async () => {
  try {
    const response = await userService.getActivities(1)
    recentActivities.value = response.data || []
  } catch (error) {
    console.error('Erreur chargement activités:', error)
  }
}

onMounted(async () => {
  await loadDashboardData()
  await creditsStore.fetchCredits()
})
</script>
