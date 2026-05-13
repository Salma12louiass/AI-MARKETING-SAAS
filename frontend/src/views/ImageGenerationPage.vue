<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <div>
        <h1 class="text-3xl font-bold">🎨 Génération d'images IA</h1>
        <p class="text-gray-600 mt-1">Créez des visuels professionnels avec Stable Diffusion</p>
      </div>
      <div class="bg-primary-50 dark:bg-primary-900/20 px-4 py-2 rounded-lg">
        <span class="text-primary-600 font-semibold">🎨 {{ creditsStore.credits }} crédits restants</span>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Formulaire -->
      <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
        <h2 class="text-xl font-semibold mb-4">Configurer votre image</h2>

        <form @submit.prevent="generateImage" class="space-y-4">
          <div>
            <label class="block text-sm font-medium mb-2">📝 Prompt</label>
            <textarea
              v-model="form.prompt"
              rows="4"
              class="w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-primary-500"
              placeholder="Décrivez l'image que vous souhaitez générer..."
              required
            ></textarea>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium mb-2">🎨 Style</label>
              <select v-model="form.style" class="w-full px-4 py-2 border rounded-xl">
                <option value="realistic">Réaliste</option>
                <option value="artistic">Artistique</option>
                <option value="anime">Anime</option>
                <option value="cinematic">Cinématique</option>
                <option value="3d">3D Render</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">⚡ Qualité</label>
              <select v-model="form.quality" class="w-full px-4 py-2 border rounded-xl">
                <option value="standard">Standard (5 crédits)</option>
                <option value="hd">HD (10 crédits)</option>
                <option value="ultra">Ultra HD (20 crédits)</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium mb-2">📐 Dimensions</label>
              <select v-model="form.size" class="w-full px-4 py-2 border rounded-xl">
                <option value="1024x1024">Carré (1024x1024)</option>
                <option value="1024x768">Paysage (1024x768)</option>
                <option value="768x1024">Portrait (768x1024)</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">🔢 Nombre</label>
              <select v-model="form.count" class="w-full px-4 py-2 border rounded-xl">
                <option value="1">1 image</option>
                <option value="2">2 images</option>
                <option value="4">4 images</option>
              </select>
            </div>
          </div>

          <div class="bg-gray-50 dark:bg-dark-100 rounded-xl p-4">
            <div class="flex justify-between items-center">
              <span class="text-gray-600">Coût estimé :</span>
              <span class="text-2xl font-bold text-primary-600">{{ estimatedCost }} crédits</span>
            </div>
            <p v-if="creditsStore.credits < estimatedCost" class="text-red-500 text-sm mt-2">
              ⚠️ Crédits insuffisants
            </p>
          </div>

          <button
            type="submit"
            :disabled="isGenerating || creditsStore.credits < estimatedCost"
            class="w-full py-3 gradient-bg text-white rounded-xl font-semibold hover:shadow-lg disabled:opacity-50"
          >
            <span v-if="isGenerating" class="inline-flex items-center">
              <span class="animate-spin mr-2">⏳</span>
              Génération...
            </span>
            <span v-else>🎨 Générer l'image</span>
          </button>
        </form>
      </div>

      <!-- Résultats -->
      <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
        <h2 class="text-xl font-semibold mb-4">✨ Résultats</h2>

        <div v-if="generatedImages.length > 0" class="space-y-4">
          <div class="grid grid-cols-2 gap-4">
            <div v-for="(image, index) in generatedImages" :key="index" class="relative group">
              <img :src="image.url" class="w-full rounded-xl shadow-md object-cover aspect-square">
              <div class="absolute inset-0 bg-black/60 opacity-0 group-hover:opacity-100 transition rounded-xl flex items-center justify-center space-x-2">
                <button @click="downloadImage(image.url)" class="p-2 bg-white rounded-lg">📥</button>
                <button @click="deleteImage(image.id)" class="p-2 bg-white rounded-lg">🗑️</button>
              </div>
            </div>
          </div>
        </div>

        <div v-else-if="isGenerating" class="h-96 flex flex-col items-center justify-center">
          <div class="w-16 h-16 border-4 border-primary-600 border-t-transparent rounded-full animate-spin mb-4"></div>
          <p class="text-gray-500">Génération en cours...</p>
        </div>

        <div v-else class="h-96 flex flex-col items-center justify-center text-center">
          <span class="text-6xl mb-4">🎨</span>
          <p class="text-gray-500">Vos images générées apparaîtront ici</p>
        </div>
      </div>
    </div>

    <!-- Historique -->
    <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
      <div class="flex justify-between items-center mb-4">
        <h2 class="text-xl font-semibold">📜 Historique</h2>
        <button @click="loadHistory" class="text-sm text-primary-600">⟳ Rafraîchir</button>
      </div>

      <div v-if="historyLoading" class="flex justify-center py-8">
        <div class="w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full animate-spin"></div>
      </div>

      <div v-else-if="history.length === 0" class="text-center py-8 text-gray-500">
        Aucun historique
      </div>

      <div v-else class="space-y-3">
        <div v-for="item in history" :key="item.id" class="flex items-center justify-between p-3 hover:bg-gray-50 rounded-xl">
          <div class="flex items-center space-x-3">
            <img :src="item.thumbnail_url" class="w-12 h-12 rounded-lg object-cover">
            <div>
              <p class="text-sm font-medium line-clamp-1">{{ item.prompt }}</p>
              <p class="text-xs text-gray-500">{{ formatDate(item.created_at) }}</p>
            </div>
          </div>
          <div class="flex space-x-2">
            <button @click="regenerateFromHistory(item)" class="text-primary-600">⟳</button>
            <button @click="downloadImage(item.image_url)" class="text-gray-600">📥</button>
            <button @click="deleteImage(item.id)" class="text-red-600">🗑️</button>
          </div>
        </div>
      </div>

      <div v-if="hasMoreHistory" class="mt-4 text-center">
        <button @click="loadMoreHistory" class="text-sm text-primary-600">Charger plus</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useCreditsStore } from '../stores/credits'
import aiService from '../services/aiService'

const creditsStore = useCreditsStore()

const form = ref({
  prompt: '',
  style: 'realistic',
  quality: 'standard',
  size: '1024x1024',
  count: 1
})

const isGenerating = ref(false)
const generatedImages = ref([])
const history = ref([])
const historyLoading = ref(false)
const currentPage = ref(1)
const hasMoreHistory = ref(false)

const estimatedCost = computed(() => {
  const costs = { standard: 5, hd: 10, ultra: 20 }
  return costs[form.value.quality] * parseInt(form.value.count)
})

const formatDate = (date) => {
  const d = new Date(date)
  const now = new Date()
  const diff = Math.floor((now - d) / 1000 / 60)
  if (diff < 1) return 'À l\'instant'
  if (diff < 60) return `Il y a ${diff} min`
  if (diff < 1440) return `Il y a ${Math.floor(diff / 60)} h`
  return d.toLocaleDateString('fr-FR')
}

const generateImage = async () => {
  if (creditsStore.credits < estimatedCost.value) {
    alert('Crédits insuffisants')
    return
  }

  isGenerating.value = true
  try {
    const result = await aiService.generateImage(form.value)
    if (result.images) {
      generatedImages.value = result.images
      await loadHistory()
      await creditsStore.fetchCredits()
    }
  } catch (error) {
    console.error('Erreur génération:', error)
    alert(error.response?.data?.message || 'Erreur lors de la génération')
  } finally {
    isGenerating.value = false
  }
}

const loadHistory = async () => {
  historyLoading.value = true
  try {
    const result = await aiService.getImageHistory(1)
    history.value = result.data || []
    hasMoreHistory.value = result.meta?.current_page < result.meta?.last_page
  } catch (error) {
    console.error('Erreur chargement historique:', error)
  } finally {
    historyLoading.value = false
  }
}

const loadMoreHistory = async () => {
  currentPage.value++
  try {
    const result = await aiService.getImageHistory(currentPage.value)
    history.value = [...history.value, ...(result.data || [])]
    hasMoreHistory.value = result.meta?.current_page < result.meta?.last_page
  } catch (error) {
    console.error('Erreur chargement:', error)
  }
}

const regenerateFromHistory = (item) => {
  form.value.prompt = item.prompt
  generateImage()
}

const downloadImage = (url) => {
  window.open(url, '_blank')
}

const deleteImage = async (id) => {
  if (confirm('Supprimer cette image ?')) {
    try {
      await aiService.deleteImage(id)
      await loadHistory()
      generatedImages.value = generatedImages.value.filter(img => img.id !== id)
    } catch (error) {
      console.error('Erreur suppression:', error)
    }
  }
}

onMounted(() => {
  loadHistory()
})
</script>
