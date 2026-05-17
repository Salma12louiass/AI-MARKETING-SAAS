<!-- frontend/src/views/ImageGenerator.vue -->

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex justify-between items-center flex-wrap gap-4">
      <div>
        <h1 class="text-3xl font-bold text-white">🎨 Génération d'images IA</h1>
        <p class="text-gray-400 mt-1">Générez des images avec Stable Diffusion</p>
      </div>
      <div class="glass rounded-xl px-4 py-2">
        <span class="text-primary-400 font-semibold">{{ creditsStore.credits }} crédits</span>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Formulaire -->
      <div class="card p-6">
        <h2 class="text-xl font-semibold text-white mb-4">Configurer votre image</h2>

        <form @submit.prevent="generateImage" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">📝 Prompt</label>
            <textarea
              v-model="form.prompt"
              rows="4"
              class="input resize-none"
              placeholder="Décrivez l'image que vous souhaitez générer..."
              required
            ></textarea>
            <p class="text-xs text-gray-500 mt-1">{{ form.prompt.length }} / 1000 caractères</p>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">🎨 Style</label>
              <select v-model="form.style" class="input">
                <option value="realistic">📷 Réaliste</option>
                <option value="artistic">🎨 Artistique</option>
                <option value="anime">🇯🇵 Anime</option>
                <option value="cinematic">🎬 Cinématique</option>
                <option value="3d">✨ 3D Render</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">⚡ Qualité</label>
              <select v-model="form.quality" class="input">
                <option value="standard">Standard (5 crédits)</option>
                <option value="hd">HD (10 crédits)</option>
                <option value="ultra">Ultra HD (20 crédits)</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">📐 Dimensions</label>
              <select v-model="form.size" class="input">
                <option value="512x512">512x512</option>
                <option value="768x768">768x768</option>
                <option value="1024x1024">1024x1024</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">🔢 Nombre</label>
              <select v-model="form.count" class="input">
                <option value="1">1 image</option>
                <option value="2">2 images</option>
                <option value="4">4 images</option>
              </select>
            </div>
          </div>

          <div class="credit-card rounded-xl p-4">
            <div class="flex justify-between items-center">
              <span class="text-gray-300">Coût estimé :</span>
              <span class="text-2xl font-bold text-primary-400">{{ estimatedCost }} crédits</span>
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
            :disabled="isGenerating || creditsStore.credits < estimatedCost"
            class="btn-primary w-full"
          >
            <span v-if="isGenerating" class="inline-flex items-center justify-center gap-2">
              <span class="spinner !w-5 !h-5"></span>
              Génération en cours...
            </span>
            <span v-else>🎨 Générer l'image</span>
          </button>
        </form>
      </div>

      <!-- Résultats -->
      <div class="card p-6">
        <h2 class="text-xl font-semibold text-white mb-4">✨ Résultats</h2>

        <div v-if="generatedImages.length > 0" class="space-y-4">
          <div class="grid grid-cols-2 gap-4">
            <div v-for="(image, index) in generatedImages" :key="index" class="image-card group">
              <img :src="image.url" class="w-full rounded-xl shadow-lg object-cover aspect-square">
              <div class="image-overlay">
                <button @click="downloadImage(image.url)" class="icon-btn" title="Télécharger">
                  📥
                </button>
                <button @click="deleteImage(image.id)" class="icon-btn" title="Supprimer">
                  🗑️
                </button>
              </div>
            </div>
          </div>
        </div>

        <div v-else-if="isGenerating" class="h-96 flex flex-col items-center justify-center text-center">
          <div class="spinner !w-16 !h-16 border-4 border-primary-500 border-t-transparent"></div>
          <p class="text-gray-400 font-medium mt-4">Génération en cours...</p>
          <p class="text-sm text-gray-500 mt-2">Cela peut prendre 15-30 secondes</p>
        </div>

        <div v-else class="h-96 flex flex-col items-center justify-center text-center">
          <div class="w-24 h-24 glass rounded-2xl flex items-center justify-center mb-4">
            <span class="text-5xl">🎨</span>
          </div>
          <p class="text-gray-400">Vos images générées apparaîtront ici</p>
          <p class="text-xs text-gray-500 mt-1">Configurez et générez</p>
        </div>
      </div>
    </div>

    <!-- Historique -->
    <div class="card p-6">
      <div class="flex justify-between items-center mb-4">
        <h2 class="text-xl font-semibold text-white">📜 Historique</h2>
        <button @click="loadHistory" class="icon-btn" title="Rafraîchir">
          ⟳
        </button>
      </div>

      <div v-if="historyLoading" class="flex justify-center py-8">
        <div class="spinner"></div>
      </div>

      <div v-else-if="history.length === 0" class="text-center py-12">
        <div class="text-5xl mb-3">📭</div>
        <p class="text-gray-400">Aucun historique</p>
        <p class="text-xs text-gray-500 mt-1">Vos générations apparaîtront ici</p>
      </div>

      <div v-else class="space-y-3 max-h-96 overflow-y-auto custom-scroll">
        <div v-for="item in history" :key="item.id" class="history-item group">
          <div class="flex items-center gap-3">
            <img :src="item.image_url" class="w-14 h-14 rounded-xl object-cover">
            <div class="flex-1 min-w-0">
              <p class="text-sm font-medium text-white truncate">{{ item.prompt || 'Sans titre' }}</p>
              <div class="flex items-center gap-3 mt-1">
                <span class="badge text-primary-500 bg-primary-500/10 border-primary-500/20 text-xs">
                  {{ item.credits_used || estimatedCost }} crédits
                </span>
                <p class="text-xs text-gray-500">{{ formatDate(item.created_at) }}</p>
              </div>
            </div>
          </div>
          <div class="flex gap-2 opacity-0 group-hover:opacity-100 transition">
            <button @click="regenerateFromHistory(item)" class="icon-btn-sm" title="Régénérer">
              ⟳
            </button>
            <button @click="downloadImage(item.image_url)" class="icon-btn-sm" title="Télécharger">
              📥
            </button>
            <button @click="deleteImage(item.id)" class="icon-btn-sm" title="Supprimer">
              🗑️
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useCreditsStore } from '../stores/credits'
import { useNotificationStore } from '../stores/notification'
import aiService from '../services/aiService'

const creditsStore = useCreditsStore()
const notificationStore = useNotificationStore()

const form = ref({
  prompt: '',
  style: 'realistic',
  quality: 'standard',
  size: '512x512',
  count: 1
})

const isGenerating = ref(false)
const generatedImages = ref([])
const history = ref([])
const historyLoading = ref(false)
const errorMessage = ref('')

const estimatedCost = computed(() => {
  const costs = { standard: 5, hd: 10, ultra: 20 }
  return costs[form.value.quality] * parseInt(form.value.count)
})

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  const now = new Date()
  const diffInMinutes = Math.floor((now - d) / 1000 / 60)

  if (diffInMinutes < 1) return "À l'instant"
  if (diffInMinutes < 60) return `Il y a ${diffInMinutes} min`
  if (diffInMinutes < 1440) return `Il y a ${Math.floor(diffInMinutes / 60)} h`
  return d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' })
}

const generateImage = async () => {
  if (!form.value.prompt.trim()) {
    errorMessage.value = 'Veuillez entrer un prompt'
    notificationStore.notifyWarning(errorMessage.value)
    return
  }

  if (creditsStore.credits < estimatedCost.value) {
    errorMessage.value = `Crédits insuffisants. Besoin de ${estimatedCost.value} crédits.`
    notificationStore.notifyLowCredits(creditsStore.credits)
    return
  }

  isGenerating.value = true
  errorMessage.value = ''
  notificationStore.notifyInfo('Génération de l\'image en cours...')

  try {
    const result = await aiService.generateImage(form.value)

    if (result.success) {
      generatedImages.value = result.images
      await loadHistory()
      await creditsStore.fetchCredits()

      notificationStore.notifySuccess(`Image générée avec succès ! Coût: ${result.total_cost} crédits`)
      notificationStore.notifyGenerationCompleted('image', result.id, { images: result.images })

      // Réinitialiser le prompt
      form.value.prompt = ''
    } else {
      errorMessage.value = result.message || 'Erreur lors de la génération'
      notificationStore.notifyError(errorMessage.value)
      notificationStore.notifyGenerationFailed('image', null, errorMessage.value)
    }
  } catch (error) {
    console.error('Erreur:', error)
    errorMessage.value = error.response?.data?.message || 'Erreur lors de la génération'
    notificationStore.notifyError(errorMessage.value)
    notificationStore.notifyGenerationFailed('image', null, errorMessage.value)
  } finally {
    isGenerating.value = false
  }
}

const loadHistory = async () => {
  historyLoading.value = true
  try {
    const result = await aiService.getImageHistory(1)
    history.value = result.data || []
  } catch (error) {
    console.error('Erreur chargement:', error)
  } finally {
    historyLoading.value = false
  }
}

const regenerateFromHistory = (item) => {
  form.value.prompt = item.prompt
  form.value.style = item.style || 'realistic'
  form.value.quality = item.quality || 'standard'
  generateImage()
  notificationStore.notifyInfo('Régénération de l\'image...')
}

const downloadImage = (url) => {
  const fullUrl = url.startsWith('http') ? url : `http://127.0.0.1:8000${url}`
  window.open(fullUrl, '_blank')
  notificationStore.notifyInfo('Téléchargement de l\'image...')
}

const deleteImage = async (id) => {
  if (!confirm('Supprimer cette image ?')) return

  try {
    await aiService.deleteImage(id)
    await loadHistory()
    generatedImages.value = generatedImages.value.filter(img => img.id !== id)
    notificationStore.notifySuccess('Image supprimée avec succès')
  } catch (error) {
    console.error('Erreur suppression:', error)
    notificationStore.notifyError('Erreur lors de la suppression')
  }
}

onMounted(async () => {
  await loadHistory()
  await creditsStore.fetchCredits()
})
</script>

<style scoped>
/* Credit Card */
.credit-card {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(139, 92, 246, 0.1));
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

/* Image Card */
.image-card {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
}

.image-card img {
  transition: transform 0.3s ease;
}

.image-card:hover img {
  transform: scale(1.05);
}

.image-overlay {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.image-card:hover .image-overlay {
  opacity: 1;
}

/* Icon Button */
.icon-btn {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 10px;
  color: white;
  font-size: 20px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.icon-btn:hover {
  background: rgba(59, 130, 246, 0.6);
  transform: scale(1.05);
}

.icon-btn-sm {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #a1a1aa;
  font-size: 16px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.icon-btn-sm:hover {
  background: rgba(59, 130, 246, 0.2);
  color: white;
  border-color: rgba(59, 130, 246, 0.3);
}

/* History Item */
.history-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  transition: all 0.3s ease;
}

.history-item:hover {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(59, 130, 246, 0.3);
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

/* Custom Scroll */
.custom-scroll::-webkit-scrollbar {
  width: 6px;
}

.custom-scroll::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
}

.custom-scroll::-webkit-scrollbar-thumb {
  background: rgba(59, 130, 246, 0.5);
  border-radius: 10px;
}

.custom-scroll::-webkit-scrollbar-thumb:hover {
  background: rgba(59, 130, 246, 0.8);
}

/* Glass effect for empty state */
.glass {
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.05);
}

/* Truncate text */
.truncate {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Spinner animation */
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

/* Aspect ratio helper */
.aspect-square {
  aspect-ratio: 1 / 1;
}
</style>
