<!-- frontend/src/pages/VideoGenerationPage.vue -->
<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex justify-between items-center flex-wrap gap-4">
      <div>
        <h1 class="text-3xl font-bold text-white">🎥 Génération de vidéos IA</h1>
        <p class="text-gray-400 mt-1">Créez des vidéos marketing professionnelles</p>
      </div>
      <div class="glass rounded-xl px-4 py-2">
        <span class="text-purple-400 font-semibold">🎬 {{ creditsStore.credits }} crédits</span>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Panneau de contrôle -->
      <div class="card p-6">
        <h2 class="text-xl font-semibold text-white mb-4">🎬 Configurer votre vidéo</h2>

        <form @submit.prevent="generateVideo" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">📝 Prompt / Description</label>
            <textarea
              v-model="form.prompt"
              rows="3"
              class="input resize-none"
              placeholder="Décrivez la vidéo que vous souhaitez créer (min 10 caractères)..."
              required
            ></textarea>
            <p class="text-xs text-gray-500 mt-1">{{ form.prompt.length }} / 2000 caractères</p>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">🤖 Modèle IA</label>
              <select v-model="form.model" class="input">
                <option v-for="model in models" :key="model.id" :value="model.id">
                  {{ model.name }}
                </option>
              </select>
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">⏱️ Durée</label>
              <select v-model="form.duration" class="input">
                <option value="5">5 sec (25 crédits)</option>
                <option value="10">10 sec (25 crédits)</option>
                <option value="15">15 sec (25 crédits)</option>
                <option value="30">30 sec (35 crédits)</option>
                <option value="60">60 sec (50 crédits)</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">📐 Format</label>
              <select v-model="form.aspectRatio" class="input">
                <option value="9:16">Portrait 9:16</option>
                <option value="16:9">Paysage 16:9</option>
                <option value="1:1">Carré 1:1</option>
              </select>
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">🎨 Style</label>
              <select v-model="form.style" class="input">
                <option value="realistic">Réaliste</option>
                <option value="cinematic">Cinématique</option>
                <option value="anime">Anime</option>
                <option value="3d">3D</option>
              </select>
            </div>
          </div>

          <div class="credit-card rounded-xl p-4">
            <div class="flex justify-between items-center">
              <span class="text-gray-300">Coût estimé :</span>
              <span class="text-2xl font-bold text-purple-400">{{ estimatedCost }} crédits</span>
            </div>
          </div>

          <div v-if="errorMessage" class="error-message">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <circle cx="10" cy="10" r="9" stroke="currentColor" stroke-width="1.5"/>
              <path d="M10 6V10M10 14H10.008" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
            {{ errorMessage }}
          </div>

          <button
            type="submit"
            :disabled="isGenerating || !form.prompt || form.prompt.length < 10 || creditsStore.credits < estimatedCost"
            class="btn-primary w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
          >
            <span v-if="isGenerating" class="inline-flex items-center justify-center gap-2">
              <span class="spinner !w-5 !h-5"></span>
              Génération en cours...
            </span>
            <span v-else>🎬 Générer la vidéo</span>
          </button>
        </form>
      </div>

      <!-- Panneau de résultat -->
      <div class="card p-6 flex flex-col">
        <h2 class="text-xl font-semibold text-white mb-4">✨ Résultat</h2>

        <div class="flex-1 min-h-[320px]">
          <div v-if="resultVideoUrl" class="space-y-4">
            <video :src="resultVideoUrl" controls class="w-full rounded-xl shadow-lg max-h-[220px] object-contain"></video>
            <div class="flex gap-3">
              <button @click="downloadVideo" class="btn-primary flex-1 bg-gradient-to-r from-purple-600 to-pink-600">
                📥 Télécharger
              </button>
              <button @click="copyVideoLink" class="btn-secondary flex-1">
                🔗 Copier lien
              </button>
            </div>
          </div>

          <div v-else-if="isGenerating && !resultVideoUrl" class="h-[280px] flex flex-col items-center justify-center text-center">
            <div class="spinner !w-16 !h-16 border-4 border-purple-500 border-t-transparent"></div>
            <p class="text-gray-400 font-medium mt-4">Génération en cours...</p>
            <p class="text-xs text-gray-500 mt-1">5-15 minutes</p>
            <p class="text-xs text-gray-500">Auto-actualisation toutes les 5 secondes</p>
          </div>

          <div v-else class="h-[280px] flex flex-col items-center justify-center text-center">
            <div class="w-20 h-20 glass rounded-2xl flex items-center justify-center mb-4">
              <span class="text-4xl">🎬</span>
            </div>
            <p class="text-gray-400">Votre vidéo apparaîtra ici</p>
            <p class="text-xs text-gray-500 mt-1">Configurez et générez</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Historique -->
    <div class="card p-6">
      <div class="flex justify-between items-center mb-4">
        <h2 class="text-xl font-semibold text-white">📜 Historique des vidéos</h2>
        <button @click="loadHistory" class="icon-btn" title="Rafraîchir">
          ⟳
        </button>
      </div>

      <div v-if="historyLoading" class="flex justify-center py-8">
        <div class="spinner"></div>
      </div>

      <div v-else-if="history.length === 0" class="text-center py-12">
        <div class="text-5xl mb-3">📭</div>
        <p class="text-gray-400">Aucune vidéo générée</p>
        <p class="text-xs text-gray-500 mt-1">Votre historique apparaîtra ici</p>
      </div>

      <div v-else class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        <div v-for="item in history.slice(0, 4)" :key="item.id" class="history-card group">
          <video :src="item.content" class="w-full h-32 object-cover rounded-t-xl"></video>
          <div class="p-3">
            <p class="text-sm font-medium text-white truncate">{{ item.prompt || 'Sans titre' }}</p>
            <div class="flex justify-between items-center mt-2">
              <span class="badge text-purple-500 bg-purple-500/10 border-purple-500/20 text-xs">
                {{ item.credits_used }} crédits
              </span>
              <button @click="deleteVideoItem(item.id)" class="text-red-500 hover:text-red-400 opacity-0 group-hover:opacity-100 transition text-sm">
                🗑️
              </button>
            </div>
            <p class="text-xs text-gray-500 mt-2">{{ formatDate(item.created_at) }}</p>
          </div>
        </div>
      </div>

      <div v-if="history.length > 4" class="text-center mt-4">
        <button @click="loadHistory" class="btn-outline text-sm py-2 px-4">
          Voir les {{ history.length }} vidéos
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useCreditsStore } from '../stores/credits'
import { useNotificationStore } from '../stores/notification'
import aiService from '../services/aiService'

const creditsStore = useCreditsStore()
const notificationStore = useNotificationStore()

const form = ref({
  prompt: '',
  model: 'marketing',
  duration: 15,
  fps: 24,
  aspectRatio: '9:16',
  style: 'realistic',
  negativePrompt: ''
})

const isGenerating = ref(false)
const historyLoading = ref(false)
const models = ref([])
const resultVideoUrl = ref('')
const errorMessage = ref('')
const history = ref([])
const generationId = ref(null)
let pollingInterval = null

const estimatedCost = computed(() => {
  const costs = { 5: 25, 10: 25, 15: 25, 30: 35, 60: 50 }
  return costs[form.value.duration] || 25
})

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  const now = new Date()
  const diffInMinutes = Math.floor((now - d) / 1000 / 60)

  if (diffInMinutes < 1) return 'À l\'instant'
  if (diffInMinutes < 60) return `Il y a ${diffInMinutes} min`
  if (diffInMinutes < 1440) return `Il y a ${Math.floor(diffInMinutes / 60)} h`
  return d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' })
}

const loadModels = async () => {
  try {
    const result = await aiService.getVideoModels()
    models.value = result.models || []
  } catch (error) {
    console.error('Erreur chargement modèles:', error)
    models.value = [
      { id: 'marketing', name: 'Marketing Video', type: 'image+voice+animation', max_duration: 60 },
      { id: 'zeroscope-small', name: 'Zeroscope Small', type: 'text-to-video', max_duration: 4 }
    ]
  }
}

const startPolling = (id) => {
  generationId.value = id
  isGenerating.value = true

  if (pollingInterval) clearInterval(pollingInterval)

  pollingInterval = setInterval(async () => {
    try {
      const status = await aiService.getVideoStatus(id)

      if (status.status === 'completed') {
        stopPolling()
        const fullUrl = status.video_url?.startsWith('http')
          ? status.video_url
          : `http://127.0.0.1:8000${status.video_url || ''}`
        resultVideoUrl.value = fullUrl
        isGenerating.value = false
        await loadHistory()
        await creditsStore.fetchCredits()

        window.toast?.success('Vidéo générée', 'Votre vidéo a été créée avec succès !')
        notificationStore.notifyGenerationCompleted('video', id, { url: fullUrl })
      } else if (status.status === 'failed') {
        stopPolling()
        isGenerating.value = false
        errorMessage.value = 'La génération vidéo a échoué'
        window.toast?.error('Erreur', 'La génération de la vidéo a échoué')
        notificationStore.notifyGenerationFailed('video', id, errorMessage.value)
      }
    } catch (error) {
      console.error('Polling error:', error)
    }
  }, 5000)
}

const stopPolling = () => {
  if (pollingInterval) {
    clearInterval(pollingInterval)
    pollingInterval = null
  }
}

const generateVideo = async () => {
  if (!form.value.prompt || form.value.prompt.length < 10) {
    errorMessage.value = 'Veuillez entrer une description d\'au moins 10 caractères'
    window.toast?.warning('Attention', errorMessage.value)
    return
  }

  if (creditsStore.credits < estimatedCost.value) {
    errorMessage.value = `Crédits insuffisants. Besoin de ${estimatedCost.value} crédits.`
    window.toast?.warning('Crédits insuffisants', errorMessage.value)
    notificationStore.notifyLowCredits(creditsStore.credits)
    return
  }

  isGenerating.value = true
  resultVideoUrl.value = ''
  errorMessage.value = ''

  window.toast?.info('Génération démarrée', 'La vidéo est en cours de création. Cela peut prendre plusieurs minutes.')

  try {
    const result = await aiService.generateVideo({
      prompt: form.value.prompt,
      model: form.value.model,
      duration: form.value.duration,
      fps: form.value.fps,
      aspectRatio: form.value.aspectRatio,
      style: form.value.style,
      negativePrompt: form.value.negativePrompt
    })

    if (result.generation_id) {
      startPolling(result.generation_id)
      notificationStore.notifyGenerationStarted('video', result.generation_id)
    } else if (result.video_url) {
      const fullUrl = result.video_url.startsWith('http')
        ? result.video_url
        : `http://127.0.0.1:8000${result.video_url}`
      resultVideoUrl.value = fullUrl
      isGenerating.value = false
      await creditsStore.fetchCredits()
      await loadHistory()

      window.toast?.success('Vidéo générée', 'Votre vidéo a été créée avec succès !')
      notificationStore.notifyGenerationCompleted('video', result.id, { url: fullUrl })
    } else if (result.error) {
      errorMessage.value = result.error
      isGenerating.value = false
      window.toast?.error('Erreur', result.error)
    }
  } catch (error) {
    console.error('Erreur génération:', error)
    errorMessage.value = error.response?.data?.error || 'Erreur lors de la génération'
    isGenerating.value = false
    window.toast?.error('Erreur', errorMessage.value)
  }
}

const loadHistory = async () => {
  historyLoading.value = true
  try {
    const result = await aiService.getVideoHistory()
    history.value = result.data || []
  } catch (error) {
    console.error('Erreur chargement historique:', error)
  } finally {
    historyLoading.value = false
  }
}

const deleteVideoItem = async (id) => {
  if (!confirm('Supprimer cette vidéo ?')) return
  try {
    await aiService.deleteVideo(id)
    await loadHistory()
    if (resultVideoUrl.value) resultVideoUrl.value = ''
    window.toast?.success('Supprimé', 'La vidéo a été supprimée avec succès')
  } catch (error) {
    console.error('Erreur suppression:', error)
    window.toast?.error('Erreur', 'Impossible de supprimer la vidéo')
  }
}

const downloadVideo = () => {
  if (resultVideoUrl.value) {
    window.open(resultVideoUrl.value, '_blank')
    window.toast?.info('Téléchargement', 'Le téléchargement va commencer...')
  }
}

const copyVideoLink = () => {
  if (resultVideoUrl.value) {
    navigator.clipboard.writeText(resultVideoUrl.value)
    window.toast?.success('Lien copié', 'Le lien a été copié dans le presse-papier')
  }
}

onUnmounted(() => {
  stopPolling()
})

onMounted(() => {
  loadModels()
  loadHistory()
})
</script>

<style scoped>
/* Card styling */
.card {
  background: rgba(20, 20, 30, 0.8);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 1rem;
  transition: all 0.3s ease;
}

.card:hover {
  border-color: rgba(139, 92, 246, 0.3);
}

/* Credit Card */
.credit-card {
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.1), rgba(59, 130, 246, 0.1));
  border: 1px solid rgba(255, 255, 255, 0.05);
}

/* Error Message */
.error-message {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 12px;
  color: #ef4444;
  font-size: 14px;
}

/* History Cards */
.history-card {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  transition: all 0.3s ease;
  overflow: hidden;
}

.history-card:hover {
  transform: translateY(-2px);
  border-color: rgba(139, 92, 246, 0.3);
  box-shadow: 0 10px 20px -5px rgba(0, 0, 0, 0.3);
}

/* Badge */
.badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 500;
}

/* Glass effect */
.glass {
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.05);
}

/* Input styling */
.input {
  width: 100%;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  color: white;
  transition: all 0.3s ease;
}

.input:focus {
  outline: none;
  border-color: #8b5cf6;
  background: rgba(255, 255, 255, 0.08);
}

.input::placeholder {
  color: #52525b;
}

/* Select styling */
select.input {
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 20 20'%3E%3Cpath stroke='%23a1a1aa' stroke-linecap='round' stroke-linejoin='round' stroke-width='1.5' d='M6 8l4 4 4-4'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 12px center;
  background-size: 20px;
}

/* Textarea styling */
textarea.input {
  resize: vertical;
}

/* Button styles */
.btn-primary {
  padding: 12px 24px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  border: none;
  border-radius: 12px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px -5px rgba(139, 92, 246, 0.4);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary {
  padding: 12px 24px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
}

.btn-outline {
  padding: 8px 20px;
  background: transparent;
  border: 1px solid rgba(139, 92, 246, 0.5);
  border-radius: 10px;
  color: #a78bfa;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-outline:hover {
  background: rgba(139, 92, 246, 0.1);
  border-color: #a78bfa;
  color: white;
}

/* Icon Button */
.icon-btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #a1a1aa;
  transition: all 0.3s ease;
  cursor: pointer;
}

.icon-btn:hover {
  background: rgba(139, 92, 246, 0.2);
  color: white;
  border-color: rgba(139, 92, 246, 0.3);
}

/* Spinner */
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.spinner {
  display: inline-block;
  width: 20px;
  height: 20px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* Video player customisation */
video {
  background: #0a0a0f;
  border-radius: 12px;
}

video::-webkit-media-controls-panel {
  background: rgba(0, 0, 0, 0.7);
}

/* Responsive */
@media (max-width: 640px) {
  .btn-primary, .btn-secondary {
    padding: 10px 16px;
    font-size: 14px;
  }

  .history-card {
    font-size: 12px;
  }
}
</style>
