<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <div>
        <h1 class="text-3xl font-bold">📝 Génération de texte IA</h1>
        <p class="text-gray-600 mt-1">Copywriting, articles, posts réseaux sociaux</p>
      </div>
      <div class="bg-green-50 dark:bg-green-900/20 px-4 py-2 rounded-lg">
        <span class="text-green-600 font-semibold">✍️ {{ creditsStore.credits }} crédits</span>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Formulaire -->
      <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
        <h2 class="text-xl font-semibold mb-4">Configurer votre texte</h2>

        <div class="mb-6">
          <div class="grid grid-cols-3 gap-2">
            <button
              v-for="type in contentTypes"
              :key="type.value"
              @click="form.type = type.value"
              :class="form.type === type.value ? 'gradient-bg text-white' : 'bg-gray-100'"
              class="py-2 rounded-lg text-sm transition"
            >
              {{ type.icon }} {{ type.name }}
            </button>
          </div>
        </div>

        <form @submit.prevent="generateText" class="space-y-4">
          <div>
            <label class="block text-sm font-medium mb-2">🎯 Sujet</label>
            <input
              v-model="form.topic"
              type="text"
              class="w-full px-4 py-3 border rounded-xl"
              placeholder="Ex: Les avantages de l'IA pour le marketing"
              required
            >
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium mb-2">🎨 Ton</label>
              <select v-model="form.tone" class="w-full px-4 py-2 border rounded-xl">
                <option value="professionnel">Professionnel</option>
                <option value="décontracté">Décontracté</option>
                <option value="enthousiaste">Enthousiaste</option>
                <option value="humoristique">Humoristique</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">🌐 Langue</label>
              <select v-model="form.language" class="w-full px-4 py-2 border rounded-xl">
                <option value="fr">Français</option>
                <option value="en">English</option>
                <option value="es">Español</option>
              </select>
            </div>
          </div>

          <div>
            <label class="block text-sm font-medium mb-2">📏 Longueur</label>
            <select v-model="form.length" class="w-full px-4 py-2 border rounded-xl">
              <option value="short">Court (100-200 mots) - 5 crédits</option>
              <option value="medium">Moyen (200-500 mots) - 10 crédits</option>
              <option value="long">Long (500-1000 mots) - 20 crédits</option>
            </select>
          </div>

          <div class="bg-gray-50 dark:bg-dark-100 rounded-xl p-4">
            <div class="flex justify-between items-center">
              <span>Coût :</span>
              <span class="text-2xl font-bold text-green-600">{{ estimatedCost }} crédits</span>
            </div>
          </div>

          <button
            type="submit"
            :disabled="isGenerating || creditsStore.credits < estimatedCost"
            class="w-full py-3 gradient-bg text-white rounded-xl font-semibold disabled:opacity-50"
          >
            {{ isGenerating ? '✍️ Génération...' : '📝 Générer le texte' }}
          </button>
        </form>
      </div>

      <!-- Résultat -->
      <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
        <div class="flex justify-between items-center mb-4">
          <h2 class="text-xl font-semibold">✨ Texte généré</h2>
          <div class="flex space-x-2">
            <button @click="copyText" class="text-gray-500 hover:text-gray-700">📋</button>
            <button @click="exportText" class="text-gray-500 hover:text-gray-700">💾</button>
          </div>
        </div>

        <div v-if="isGenerating" class="h-96 flex flex-col items-center justify-center">
          <div class="w-16 h-16 border-4 border-green-600 border-t-transparent rounded-full animate-spin mb-4"></div>
          <p class="text-gray-500">Génération en cours...</p>
        </div>

        <div v-else-if="generatedText" class="prose max-w-none">
          <div class="bg-gray-50 dark:bg-dark-100 rounded-xl p-6">
            <p class="whitespace-pre-wrap">{{ generatedText }}</p>
          </div>
          <div class="flex space-x-3 mt-4">
            <button @click="regenerateText" class="flex-1 py-2 bg-gray-100 rounded-lg">⟳ Regénérer</button>
            <button @click="saveToHistory" class="flex-1 py-2 bg-green-600 text-white rounded-lg">💾 Sauvegarder</button>
          </div>
        </div>

        <div v-else class="h-96 flex flex-col items-center justify-center text-center">
          <span class="text-6xl mb-4">✍️</span>
          <p class="text-gray-500">Votre texte apparaîtra ici</p>
        </div>
      </div>
    </div>

    <!-- Historique -->
    <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
      <h2 class="text-xl font-semibold mb-4">📜 Historique des textes</h2>

      <div v-if="historyLoading" class="flex justify-center py-8">
        <div class="w-8 h-8 border-4 border-green-600 border-t-transparent rounded-full animate-spin"></div>
      </div>

      <div v-else-if="history.length === 0" class="text-center py-8 text-gray-500">
        Aucun historique
      </div>

      <div v-else class="space-y-3">
        <div v-for="item in history" :key="item.id" class="p-4 border rounded-xl hover:bg-gray-50">
          <p class="font-medium">{{ item.topic }}</p>
          <p class="text-sm text-gray-500 mt-1 line-clamp-2">{{ item.content?.substring(0, 150) }}...</p>
          <div class="flex justify-between items-center mt-2">
            <p class="text-xs text-gray-400">{{ formatDate(item.created_at) }}</p>
            <div class="flex space-x-2">
              <button @click="useText(item)" class="text-green-600 text-sm">📝 Utiliser</button>
              <button @click="deleteText(item.id)" class="text-red-600 text-sm">🗑️</button>
            </div>
          </div>
        </div>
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
  topic: '',
  type: 'social',
  tone: 'professionnel',
  language: 'fr',
  length: 'medium'
})

const isGenerating = ref(false)
const generatedText = ref('')
const history = ref([])
const historyLoading = ref(false)
const currentGenerationId = ref(null)

const contentTypes = [
  { value: 'social', name: 'Social', icon: '📱' },
  { value: 'blog', name: 'Blog', icon: '📝' },
  { value: 'ads', name: 'Publicité', icon: '📢' },
  { value: 'email', name: 'Email', icon: '✉️' }
]

const estimatedCost = computed(() => {
  const costs = { short: 5, medium: 10, long: 20 }
  return costs[form.value.length]
})

const formatDate = (date) => {
  return new Date(date).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
}

const generateText = async () => {
  if (creditsStore.credits < estimatedCost.value) {
    alert('Crédits insuffisants')
    return
  }

  isGenerating.value = true
  try {
    const result = await aiService.generateText(form.value)
    generatedText.value = result.content || result.text
    currentGenerationId.value = result.id
    await loadHistory()
    await creditsStore.fetchCredits()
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
    const result = await aiService.getTextHistory()
    history.value = result.data || []
  } catch (error) {
    console.error('Erreur chargement:', error)
  } finally {
    historyLoading.value = false
  }
}

const regenerateText = () => {
  generateText()
}

const saveToHistory = async () => {
  if (currentGenerationId.value) {
    alert('✅ Texte sauvegardé')
  }
}

const copyText = () => {
  navigator.clipboard.writeText(generatedText.value)
  alert('📋 Texte copié !')
}

const exportText = () => {
  const blob = new Blob([generatedText.value], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `texte-${Date.now()}.txt`
  a.click()
  URL.revokeObjectURL(url)
}

const useText = (item) => {
  generatedText.value = item.content
  form.value.topic = item.topic
}

const deleteText = async (id) => {
  if (confirm('Supprimer ce texte ?')) {
    try {
      await aiService.deleteText(id)
      await loadHistory()
    } catch (error) {
      console.error('Erreur suppression:', error)
    }
  }
}

onMounted(() => {
  loadHistory()
})
</script>
