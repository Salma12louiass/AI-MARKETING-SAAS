<template>
  <div class="space-y-8">
    <!-- Loading State -->
    <div v-if="isLoading" class="flex items-center justify-center h-96">
      <div class="text-center">
        <div class="w-16 h-16 border-4 border-primary-500 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
        <p class="text-gray-400">Chargement de votre tableau de bord...</p>
      </div>
    </div>

    <!-- Content -->
    <div v-else>
      <!-- Welcome Banner -->
      <div class="relative overflow-hidden rounded-2xl bg-gradient-primary p-8 text-white">
        <div class="relative z-10">
          <div class="flex items-center gap-3 mb-2">
            <span class="text-4xl">👋</span>
            <h1 class="text-3xl font-bold">Bienvenue, {{ userName }} !</h1>
          </div>
          <p class="text-white/80 text-lg mb-6">Voici votre tableau de bord marketing IA</p>
          <div class="flex flex-wrap gap-3">
            <div class="glass-white rounded-xl px-4 py-2">
              <span class="text-sm">📧 {{ userEmail }}</span>
            </div>
            <div class="glass-white rounded-xl px-4 py-2">
              <span class="text-sm">💰 {{ creditsStore.credits }} crédits restants</span>
            </div>
            <div class="glass-white rounded-xl px-4 py-2">
              <span class="text-sm">📅 Membre depuis {{ memberSince }}</span>
            </div>
          </div>
        </div>
        <!-- Animated background -->
        <div class="absolute top-0 right-0 w-64 h-64 bg-white/10 rounded-full blur-3xl -mr-32 -mt-32"></div>
        <div class="absolute bottom-0 left-0 w-48 h-48 bg-white/10 rounded-full blur-3xl -ml-24 -mb-24"></div>
      </div>

      <!-- Stats Grid -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div class="card card-hover p-6">
          <div class="flex items-center justify-between mb-4">
            <div class="w-12 h-12 rounded-xl bg-primary-500/10 flex items-center justify-center">
              <span class="text-2xl">⚡</span>
            </div>
            <span class="badge text-green-500 bg-green-500/10 border-green-500/20">
              +{{ stats.creditsGrowth }}%
            </span>
          </div>
          <h3 class="text-gray-400 text-sm mb-1">Crédits utilisés</h3>
          <p class="text-3xl font-bold text-white">{{ stats.creditsUsed }}</p>
          <p class="text-xs text-gray-500 mt-2">Ce mois-ci</p>
        </div>

        <div class="card card-hover p-6">
          <div class="flex items-center justify-between mb-4">
            <div class="w-12 h-12 rounded-xl bg-secondary-500/10 flex items-center justify-center">
              <span class="text-2xl">🎨</span>
            </div>
            <span class="badge text-green-500 bg-green-500/10 border-green-500/20">
              +{{ stats.generationsGrowth }}%
            </span>
          </div>
          <h3 class="text-gray-400 text-sm mb-1">Générations IA</h3>
          <p class="text-3xl font-bold text-white">{{ stats.totalGenerations }}</p>
          <p class="text-xs text-gray-500 mt-2">Total depuis le début</p>
        </div>

        <div class="card card-hover p-6">
          <div class="flex items-center justify-between mb-4">
            <div class="w-12 h-12 rounded-xl bg-cyan-500/10 flex items-center justify-center">
              <span class="text-2xl">📊</span>
            </div>
            <span class="badge text-green-500 bg-green-500/10 border-green-500/20">
              +{{ stats.campaignsGrowth }}%
            </span>
          </div>
          <h3 class="text-gray-400 text-sm mb-1">Campagnes actives</h3>
          <p class="text-3xl font-bold text-white">{{ stats.activeCampaigns }}</p>
          <p class="text-xs text-gray-500 mt-2">En cours</p>
        </div>

        <div class="card card-hover p-6">
          <div class="flex items-center justify-between mb-4">
            <div class="w-12 h-12 rounded-xl bg-emerald-500/10 flex items-center justify-center">
              <span class="text-2xl">💰</span>
            </div>
            <span class="badge text-green-500 bg-green-500/10 border-green-500/20">
              +{{ stats.roiGrowth }}%
            </span>
          </div>
          <h3 class="text-gray-400 text-sm mb-1">ROI estimé</h3>
          <p class="text-3xl font-bold text-white">{{ stats.roi }}%</p>
          <p class="text-xs text-gray-500 mt-2">Sur les campagnes</p>
        </div>
      </div>

      <!-- Charts Section -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <!-- Usage Chart -->
        <div class="card p-6">
          <div class="flex justify-between items-center mb-6">
            <h3 class="text-lg font-semibold text-white">📊 Utilisation des crédits</h3>
            <span class="text-xs text-gray-500">7 derniers jours</span>
          </div>
          <div class="space-y-3">
            <div v-for="day in usageData" :key="day.date" class="flex items-center gap-3">
              <span class="text-sm text-gray-400 w-10">{{ day.date }}</span>
              <div class="flex-1">
                <div class="h-2 bg-dark-300 rounded-full overflow-hidden">
                  <div
                    class="h-full bg-gradient-to-r from-primary-500 to-secondary-500 rounded-full transition-all duration-500"
                    :style="{ width: (day.credits / maxDailyCredits) * 100 + '%' }"
                  ></div>
                </div>
              </div>
              <span class="text-sm font-medium text-white w-20 text-right">{{ day.credits }} crédits</span>
            </div>
          </div>
        </div>

        <!-- Generation Types -->
        <div class="card p-6">
          <h3 class="text-lg font-semibold text-white mb-6">🎯 Répartition par type</h3>
          <div class="space-y-5">
            <div v-for="type in generationTypes" :key="type.name" class="flex items-center gap-4">
              <div class="w-10 h-10 rounded-xl bg-dark-300 flex items-center justify-center text-xl">
                {{ type.icon }}
              </div>
              <div class="flex-1">
                <div class="flex justify-between mb-1">
                  <span class="font-medium text-white">{{ type.name }}</span>
                  <span class="text-sm text-gray-400">{{ type.count }} générations</span>
                </div>
                <div class="h-1.5 bg-dark-300 rounded-full overflow-hidden">
                  <div
                    class="h-full bg-gradient-to-r from-secondary-500 to-primary-500 rounded-full transition-all duration-500"
                    :style="{ width: (type.count / maxTypeCount) * 100 + '%' }"
                  ></div>
                </div>
                <p class="text-xs text-gray-500 mt-1">{{ type.percentage }}% du total</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Activities Section -->
      <div class="card p-6">
        <div class="flex justify-between items-center mb-6 flex-wrap gap-4">
          <h3 class="text-lg font-semibold text-white">📜 Activités récentes</h3>
          <div class="flex gap-3">
            <select
              v-model="activityFilter"
              class="input !py-2 !px-3 text-sm w-40"
            >
              <option value="all">Toutes les activités</option>
              <option value="voice">🎤 Générations vocales</option>
              <option value="image">🎨 Générations d'images</option>
              <option value="video">🎥 Générations de vidéos</option>
              <option value="text">📝 Générations de texte</option>
              <option value="transcription">📋 Transcriptions</option>
              <option value="clone">🎭 Clonages vocaux</option>
              <option value="clean">🧹 Nettoyages audio</option>
            </select>
            <button
              @click="loadAllData"
              class="btn-secondary !py-2 !px-4 text-sm"
            >
              ⟳ Rafraîchir
            </button>
          </div>
        </div>

        <div v-if="activitiesLoading" class="flex justify-center py-12">
          <div class="w-10 h-10 border-3 border-primary-500 border-t-transparent rounded-full animate-spin"></div>
        </div>

        <div v-else-if="filteredActivities.length === 0" class="text-center py-16">
          <div class="text-6xl mb-4">📭</div>
          <p class="text-gray-400">Aucune activité récente</p>
          <p class="text-sm text-gray-500 mt-2">Commencez à générer du contenu pour voir vos activités ici</p>
        </div>

        <div v-else class="space-y-3 max-h-[500px] overflow-y-auto custom-scroll">
          <div
            v-for="activity in filteredActivities"
            :key="activity.id"
            class="glass p-4 rounded-xl hover:bg-dark-300/50 transition-all"
          >
            <div class="flex items-start justify-between gap-4">
              <div class="flex items-start gap-4 flex-1">
                <div
                  class="w-12 h-12 rounded-xl flex items-center justify-center text-2xl flex-shrink-0"
                  :class="getActivityColor(activity.type)"
                >
                  {{ getActivityIcon(activity.type) }}
                </div>
                <div class="flex-1">
                  <div class="flex items-center gap-2 flex-wrap mb-1">
                    <h4 class="font-semibold text-white">{{ getActivityTitle(activity) }}</h4>
                    <span v-if="activity.credits_used" class="badge text-xs !py-0.5">
                      -{{ activity.credits_used }} crédits
                    </span>
                  </div>
                  <p class="text-sm text-gray-400">{{ getActivityDescription(activity) }}</p>
                  <p class="text-xs text-gray-500 mt-2">{{ formatDate(activity.created_at) }}</p>
                </div>
              </div>
              <div class="flex gap-2 flex-shrink-0">
                <button
                  v-if="activity.content && activity.type === 'voice'"
                  @click="playAudio(activity.content)"
                  class="w-9 h-9 rounded-lg bg-primary-500/20 text-primary-500 hover:bg-primary-500/30 transition-colors flex items-center justify-center"
                  title="Écouter"
                >
                  ▶️
                </button>
                <button
                  v-if="activity.content && activity.type === 'clean'"
                  @click="playAudio(activity.content)"
                  class="w-9 h-9 rounded-lg bg-primary-500/20 text-primary-500 hover:bg-primary-500/30 transition-colors flex items-center justify-center"
                  title="Écouter"
                >
                  ▶️
                </button>
                <button
                  v-if="activity.content && activity.type === 'image'"
                  @click="viewImage(activity.content)"
                  class="w-9 h-9 rounded-lg bg-secondary-500/20 text-secondary-500 hover:bg-secondary-500/30 transition-colors flex items-center justify-center"
                  title="Voir l'image"
                >
                  🖼️
                </button>
                <button
                  v-if="activity.content && activity.type === 'text'"
                  @click="copyText(activity.content)"
                  class="w-9 h-9 rounded-lg bg-emerald-500/20 text-emerald-500 hover:bg-emerald-500/30 transition-colors flex items-center justify-center"
                  title="Copier le texte"
                >
                  📋
                </button>
                <button
                  @click="deleteActivity(activity.id)"
                  class="w-9 h-9 rounded-lg bg-red-500/20 text-red-500 hover:bg-red-500/30 transition-colors flex items-center justify-center"
                  title="Supprimer"
                >
                  🗑️
                </button>
              </div>
            </div>
          </div>
        </div>

        <div v-if="hasMoreActivities" class="mt-6 text-center">
          <button
            @click="loadMoreActivities"
            class="btn-outline !py-2 !px-6 text-sm"
          >
            Charger plus d'activités
          </button>
        </div>
      </div>

      <!-- Credit Alert -->
      <div v-if="creditsStore.credits < 100" class="relative overflow-hidden rounded-2xl bg-gradient-to-r from-amber-500/10 to-orange-500/10 border border-amber-500/20 p-6">
        <div class="relative z-10 flex items-center justify-between flex-wrap gap-4">
          <div class="flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-amber-500/20 flex items-center justify-center text-2xl">
              ⚠️
            </div>
            <div>
              <h3 class="font-semibold text-white">Crédits IA faibles</h3>
              <p class="text-sm text-gray-400">Il vous reste <span class="text-amber-500 font-semibold">{{ creditsStore.credits }}</span> crédits</p>
            </div>
          </div>
          <button
            @click="router.push('/dashboard/billing')"
            class="btn-primary !py-2 !px-6"
          >
            Recharger maintenant →
          </button>
        </div>
        <div class="absolute top-0 right-0 w-32 h-32 bg-amber-500/10 rounded-full blur-2xl -mr-16 -mt-16"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useCreditsStore } from '../stores/credits'
import api from '../services/api'

const router = useRouter()
const authStore = useAuthStore()
const creditsStore = useCreditsStore()

// États
const isLoading = ref(false)
const activitiesLoading = ref(false)
const activities = ref([])
const currentPage = ref(1)
const hasMoreActivities = ref(false)
const activityFilter = ref('all')
const stats = ref({
  creditsUsed: 0,
  creditsGrowth: 12,
  totalGenerations: 0,
  generationsGrowth: 23,
  activeCampaigns: 5,
  campaignsGrowth: 5,
  roi: 342,
  roiGrowth: 67
})
const usageData = ref([])
const generationTypes = ref([])
const maxDailyCredits = ref(100)
const maxTypeCount = ref(1)

// Données utilisateur
const userName = computed(() => authStore.user?.name || authStore.user?.email?.split('@')[0] || 'Utilisateur')
const userEmail = computed(() => authStore.user?.email || '')
const memberSince = computed(() => {
  if (authStore.user?.created_at) {
    return new Date(authStore.user.created_at).toLocaleDateString('fr-FR', { month: 'long', year: 'numeric' })
  }
  return 'Nouveau membre'
})

// Filtrer les activités
const filteredActivities = computed(() => {
  if (activityFilter.value === 'all') return activities.value
  return activities.value.filter(a => a.type === activityFilter.value)
})

// Icônes et couleurs
const getActivityIcon = (type) => {
  const icons = {
    voice: '🎤',
    image: '🎨',
    video: '🎥',
    text: '📝',
    transcription: '📋',
    clone: '🎭',
    clean: '🧹'
  }
  return icons[type] || '📊'
}

const getActivityColor = (type) => {
  const colors = {
    voice: 'bg-purple-500/20 text-purple-500',
    image: 'bg-blue-500/20 text-blue-500',
    video: 'bg-red-500/20 text-red-500',
    text: 'bg-green-500/20 text-green-500',
    transcription: 'bg-yellow-500/20 text-yellow-500',
    clone: 'bg-pink-500/20 text-pink-500',
    clean: 'bg-cyan-500/20 text-cyan-500'
  }
  return colors[type] || 'bg-gray-500/20 text-gray-500'
}

const getActivityTitle = (activity) => {
  const titles = {
    voice: 'Génération vocale',
    image: 'Génération d\'image',
    video: 'Génération de vidéo',
    text: 'Génération de texte',
    transcription: 'Transcription audio',
    clone: 'Clonage vocal',
    clean: 'Nettoyage audio'
  }
  return titles[activity.type] || 'Activité'
}

const getActivityDescription = (activity) => {
  if (activity.prompt) return activity.prompt.substring(0, 100)
  if (activity.type === 'clone') return `Voix clonée: ${activity.name || 'Sans nom'}`
  if (activity.type === 'clean') return `Audio nettoyé`
  if (activity.type === 'transcription') return `Texte transcrit`
  return 'Aucune description'
}

// Formater la date
const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  const now = new Date()
  const diffInSeconds = Math.floor((now - d) / 1000)
  const diffInMinutes = Math.floor(diffInSeconds / 60)
  const diffInHours = Math.floor(diffInMinutes / 60)
  const diffInDays = Math.floor(diffInHours / 24)

  if (diffInSeconds < 60) {
    return 'À l\'instant'
  } else if (diffInMinutes < 60) {
    return `Il y a ${diffInMinutes} minute${diffInMinutes > 1 ? 's' : ''}`
  } else if (diffInHours < 24) {
    return `Il y a ${diffInHours} heure${diffInHours > 1 ? 's' : ''}`
  } else if (diffInDays < 7) {
    return `Il y a ${diffInDays} jour${diffInDays > 1 ? 's' : ''}`
  } else {
    return d.toLocaleDateString('fr-FR', {
      day: 'numeric',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit'
    })
  }
}

// Charger toutes les données
const loadAllData = async () => {
  isLoading.value = true
  try {
    await Promise.all([
      loadStats(),
      loadUsageChart(),
      loadGenerationTypes(),
      loadActivities()
    ])
  } catch (error) {
    console.error('Erreur chargement données:', error)
  } finally {
    isLoading.value = false
  }
}

// Charger les statistiques
const loadStats = async () => {
  try {
    const response = await api.get('/dashboard/stats')
    stats.value = { ...stats.value, ...response.data }
  } catch (error) {
    console.error('Erreur chargement stats:', error)
  }
}

// Charger le graphique d'utilisation
const loadUsageChart = async () => {
  try {
    const response = await api.get('/dashboard/usage-chart')
    usageData.value = response.data || []
    if (usageData.value.length > 0) {
      maxDailyCredits.value = Math.max(...usageData.value.map(d => d.credits), 100)
    }
  } catch (error) {
    console.error('Erreur chargement graphique:', error)
    usageData.value = [
      { date: 'Lun', credits: 25 },
      { date: 'Mar', credits: 40 },
      { date: 'Mer', credits: 30 },
      { date: 'Jeu', credits: 55 },
      { date: 'Ven', credits: 45 },
      { date: 'Sam', credits: 70 },
      { date: 'Dim', credits: 90 }
    ]
    maxDailyCredits.value = 100
  }
}

// Charger les types de générations
const loadGenerationTypes = async () => {
  try {
    const response = await api.get('/dashboard/generation-types')
    generationTypes.value = response.data || []
    if (generationTypes.value.length > 0) {
      maxTypeCount.value = Math.max(...generationTypes.value.map(t => t.count), 1)
    }
  } catch (error) {
    console.error('Erreur chargement types:', error)
    generationTypes.value = [
      { name: 'Voix', icon: '🎤', count: 45, percentage: 45 },
      { name: 'Images', icon: '🎨', count: 30, percentage: 30 },
      { name: 'Vidéos', icon: '🎥', count: 15, percentage: 15 },
      { name: 'Textes', icon: '📝', count: 10, percentage: 10 }
    ]
    maxTypeCount.value = 45
  }
}

// Charger les activités
const loadActivities = async (page = 1) => {
  activitiesLoading.value = true
  try {
    const response = await api.get('/dashboard/activities', { params: { page, limit: 20 } })
    if (page === 1) {
      activities.value = response.data || []
    } else {
      activities.value = [...activities.value, ...(response.data || [])]
    }
    currentPage.value = page
    hasMoreActivities.value = response.data?.length === 20
  } catch (error) {
    console.error('Erreur chargement activités:', error)
    if (page === 1) {
      activities.value = getDemoActivities()
    }
  } finally {
    activitiesLoading.value = false
  }
}

// Données de démonstration
const getDemoActivities = () => {
  return [
    { id: 1, type: 'voice', prompt: 'Bonjour et bienvenue sur notre plateforme', credits_used: 10, created_at: new Date().toISOString() },
    { id: 2, type: 'clone', name: 'MaVoixTest', credits_used: 50, created_at: new Date(Date.now() - 3600000).toISOString() },
    { id: 3, type: 'clean', credits_used: 3, created_at: new Date(Date.now() - 7200000).toISOString() },
    { id: 4, type: 'transcription', content: 'Ceci est un test de transcription', credits_used: 5, created_at: new Date(Date.now() - 86400000).toISOString() }
  ]
}

const loadMoreActivities = () => {
  loadActivities(currentPage.value + 1)
}

// Actions
const playAudio = (url) => {
  const fullUrl = url.startsWith('http') ? url : `http://127.0.0.1:8000${url}`
  const audio = new Audio(fullUrl)
  audio.play().catch(e => console.error('Erreur lecture:', e))
}

const viewImage = (url) => {
  const fullUrl = url.startsWith('http') ? url : `http://127.0.0.1:8000${url}`
  window.open(fullUrl, '_blank')
}

const copyText = (text) => {
  navigator.clipboard.writeText(text)
  // Vous pouvez utiliser une notification toast ici
  alert('📋 Texte copié dans le presse-papier !')
}

const deleteActivity = async (id) => {
  if (!confirm('Supprimer cette activité ?')) return

  try {
    await api.delete(`/dashboard/activities/${id}`)
    activities.value = activities.value.filter(a => a.id !== id)
    alert('✅ Activité supprimée')
  } catch (error) {
    console.error('Erreur suppression:', error)
    alert('❌ Erreur lors de la suppression')
  }
}

let refreshInterval = null

onMounted(() => {
  loadAllData()
  creditsStore.fetchCredits()

  refreshInterval = setInterval(() => {
    loadStats()
    loadUsageChart()
    loadGenerationTypes()
    creditsStore.fetchCredits()
  }, 30000)
})

onUnmounted(() => {
  if (refreshInterval) clearInterval(refreshInterval)
})
</script>

<style scoped>
/* Scrollbar personnalisée pour la section des activités */
.custom-scroll::-webkit-scrollbar {
  width: 6px;
}

.custom-scroll::-webkit-scrollbar-track {
  background: #1a1a2e;
  border-radius: 10px;
}

.custom-scroll::-webkit-scrollbar-thumb {
  background: #3b82f6;
  border-radius: 10px;
}

.custom-scroll::-webkit-scrollbar-thumb:hover {
  background: #8b5cf6;
}

/* Animation pour les cartes */
.card {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.card:hover {
  transform: translateY(-4px);
}

/* Glass effect pour les badges */
.glass-white {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
}
</style>
