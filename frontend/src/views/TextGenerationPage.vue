<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex justify-between items-center flex-wrap gap-4">
      <div>
        <h1 class="text-3xl font-bold text-white">📝 Génération de texte IA</h1>
        <p class="text-gray-400 mt-1">Copywriting, articles, posts réseaux sociaux</p>
      </div>
      <div class="glass rounded-xl px-4 py-2">
        <span class="text-green-400 font-semibold">✍️ {{ creditsStore.credits }} crédits</span>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Formulaire -->
      <div class="card p-6">
        <h2 class="text-xl font-semibold text-white mb-4">Configurer votre texte</h2>

        <div class="mb-6">
          <div class="grid grid-cols-4 gap-2">
            <button
              v-for="type in contentTypes"
              :key="type.value"
              @click="form.type = type.value"
              :class="form.type === type.value ? 'type-btn-active' : 'type-btn-inactive'"
              class="py-2.5 rounded-xl text-sm font-medium transition-all duration-200"
            >
              <span class="mr-1">{{ type.icon }}</span> {{ type.name }}
            </button>
          </div>
        </div>

        <form @submit.prevent="generateText" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">🎯 Sujet / Thème</label>
            <input
              v-model="form.topic"
              type="text"
              class="input"
              placeholder="Ex: Les avantages de l'IA pour le marketing digital"
              required
            >
            <p class="text-xs text-gray-500 mt-1">{{ form.topic.length }} / 200 caractères</p>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">🎨 Ton</label>
              <select v-model="form.tone" class="input">
                <option value="professionnel">💼 Professionnel</option>
                <option value="décontracté">😊 Décontracté</option>
                <option value="enthousiaste">🎉 Enthousiaste</option>
                <option value="humoristique">😄 Humoristique</option>
                <option value="inspirant">✨ Inspirant</option>
                <option value="urgent">⚠️ Urgent</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">🌐 Langue</label>
              <select v-model="form.language" class="input">
                <option value="fr">🇫🇷 Français</option>
                <option value="en">🇬🇧 English</option>
                <option value="es">🇪🇸 Español</option>
                <option value="ar">🇸🇦 العربية</option>
              </select>
            </div>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">📏 Longueur</label>
            <div class="grid grid-cols-3 gap-2">
              <button
                type="button"
                @click="form.length = 'short'"
                :class="form.length === 'short' ? 'length-btn-active' : 'length-btn-inactive'"
                class="py-2 rounded-xl text-sm transition-all"
              >
                📄 Court<br><span class="text-xs opacity-70">5 crédits</span>
              </button>
              <button
                type="button"
                @click="form.length = 'medium'"
                :class="form.length === 'medium' ? 'length-btn-active' : 'length-btn-inactive'"
                class="py-2 rounded-xl text-sm transition-all"
              >
                📚 Moyen<br><span class="text-xs opacity-70">10 crédits</span>
              </button>
              <button
                type="button"
                @click="form.length = 'long'"
                :class="form.length === 'long' ? 'length-btn-active' : 'length-btn-inactive'"
                class="py-2 rounded-xl text-sm transition-all"
              >
                📖 Long<br><span class="text-xs opacity-70">20 crédits</span>
              </button>
            </div>
          </div>

          <div class="credit-card rounded-xl p-4">
            <div class="flex justify-between items-center">
              <span class="text-gray-300">Coût estimé :</span>
              <span class="text-2xl font-bold text-green-400">{{ estimatedCost }} crédits</span>
            </div>
            <p class="text-xs text-gray-500 mt-1">Génération instantanée avec IA avancée</p>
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
            :disabled="isGenerating || creditsStore.credits < estimatedCost || !form.topic"
            class="btn-primary w-full"
          >
            <span v-if="isGenerating" class="inline-flex items-center justify-center gap-2">
              <span class="spinner !w-5 !h-5"></span>
              Génération en cours...
            </span>
            <span v-else>📝 Générer le texte</span>
          </button>
        </form>
      </div>

      <!-- Résultat -->
      <div class="card p-6">
        <div class="flex justify-between items-center mb-4">
          <h2 class="text-xl font-semibold text-white">✨ Texte généré</h2>
          <div class="flex gap-2">
            <button @click="copyText" class="icon-btn" title="Copier">
              📋
            </button>
            <button @click="exportText" class="icon-btn" title="Exporter">
              💾
            </button>
          </div>
        </div>

        <div v-if="isGenerating" class="h-96 flex flex-col items-center justify-center text-center">
          <div class="spinner !w-16 !h-16 border-4 border-green-500 border-t-transparent"></div>
          <p class="text-gray-400 font-medium mt-4">Génération en cours...</p>
          <p class="text-sm text-gray-500 mt-2">Création de contenu optimisé pour vous</p>
          <div class="mt-4 flex gap-1">
            <div class="w-2 h-2 bg-green-500 rounded-full animate-bounce" style="animation-delay: 0s"></div>
            <div class="w-2 h-2 bg-green-500 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
            <div class="w-2 h-2 bg-green-500 rounded-full animate-bounce" style="animation-delay: 0.4s"></div>
          </div>
        </div>

        <div v-else-if="generatedText" class="result-container">
          <div class="text-card p-5 rounded-xl">
            <div class="flex items-center gap-2 mb-3 pb-2 border-b border-white/10">
              <span class="text-green-500">✨</span>
              <span class="text-xs text-gray-400">Contenu généré par IA</span>
            </div>
            <div class="prose-custom">
              <p class="whitespace-pre-wrap text-gray-200 leading-relaxed">{{ generatedText }}</p>
            </div>
          </div>
          <div class="flex gap-3 mt-4">
            <button @click="regenerateText" class="btn-secondary flex-1">
              ⟳ Regénérer
            </button>
            <button @click="saveToHistory" class="btn-primary flex-1">
              💾 Sauvegarder
            </button>
          </div>
        </div>

        <div v-else class="h-96 flex flex-col items-center justify-center text-center">
          <div class="w-24 h-24 glass rounded-2xl flex items-center justify-center mb-4">
            <span class="text-5xl">✍️</span>
          </div>
          <p class="text-gray-400">Votre texte apparaîtra ici</p>
          <p class="text-xs text-gray-500 mt-1">Configurez et générez</p>
        </div>
      </div>
    </div>

    <!-- Historique -->
    <div class="card p-6">
      <div class="flex justify-between items-center mb-4">
        <h2 class="text-xl font-semibold text-white">📜 Historique des textes</h2>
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
        <p class="text-xs text-gray-500 mt-1">Vos textes générés apparaîtront ici</p>
      </div>

      <div v-else class="space-y-3 max-h-96 overflow-y-auto custom-scroll">
        <div v-for="item in history" :key="item.id" class="history-item group">
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2 mb-1">
              <span class="text-sm">{{ getTypeIcon(item.type) }}</span>
              <p class="font-medium text-white truncate">{{ item.topic || 'Sans titre' }}</p>
            </div>
            <p class="text-sm text-gray-400 line-clamp-2">{{ item.content?.substring(0, 120) }}...</p>
            <div class="flex items-center gap-3 mt-2">
              <span class="badge text-green-500 bg-green-500/10 border-green-500/20 text-xs">
                {{ getTypeName(item.type) }}
              </span>
              <p class="text-xs text-gray-500">{{ formatDate(item.created_at) }}</p>
            </div>
          </div>
          <div class="flex gap-2 opacity-0 group-hover:opacity-100 transition-all duration-200">
            <button @click="useText(item)" class="icon-btn-sm" title="Utiliser">
              📝
            </button>
            <button @click="copyTextFromHistory(item)" class="icon-btn-sm" title="Copier">
              📋
            </button>
            <button @click="deleteText(item.id)" class="icon-btn-sm" title="Supprimer">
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
const errorMessage = ref('')

const contentTypes = [
  { value: 'social', name: 'Social', icon: '📱' },
  { value: 'blog', name: 'Blog', icon: '📝' },
  { value: 'ads', name: 'Publicité', icon: '📢' },
  { value: 'email', name: 'Email', icon: '✉️' }
]

const getTypeIcon = (type) => {
  const icons = { social: '📱', blog: '📝', ads: '📢', email: '✉️' }
  return icons[type] || '📄'
}

const getTypeName = (type) => {
  const names = { social: 'Réseaux sociaux', blog: 'Article blog', ads: 'Publicité', email: 'Email marketing' }
  return names[type] || 'Texte'
}

const estimatedCost = computed(() => {
  const costs = { short: 5, medium: 10, long: 20 }
  return costs[form.value.length]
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

const generateText = async () => {
  if (!form.value.topic.trim()) {
    errorMessage.value = 'Veuillez entrer un sujet'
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
  notificationStore.notifyInfo('Génération du texte en cours...')

  try {
    const result = await aiService.generateText(form.value)
    generatedText.value = result.content || result.text
    currentGenerationId.value = result.id
    await loadHistory()
    await creditsStore.fetchCredits()

    notificationStore.notifySuccess('Texte généré avec succès !')
  } catch (error) {
    console.error('Erreur génération:', error)
    errorMessage.value = error.response?.data?.message || 'Erreur lors de la génération'
    notificationStore.notifyError(errorMessage.value)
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
  notificationStore.notifyInfo('Régénération du texte...')
}

const saveToHistory = async () => {
  if (currentGenerationId.value) {
    notificationStore.notifySuccess('✅ Texte sauvegardé dans l\'historique')
  } else if (generatedText.value) {
    notificationStore.notifySuccess('✅ Texte sauvegardé')
  }
}

const copyText = () => {
  navigator.clipboard.writeText(generatedText.value)
  notificationStore.notifySuccess('📋 Texte copié dans le presse-papier')
}

const copyTextFromHistory = (item) => {
  navigator.clipboard.writeText(item.content)
  notificationStore.notifySuccess('📋 Texte copié dans le presse-papier')
}

const exportText = () => {
  const blob = new Blob([generatedText.value], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `texte-${Date.now()}.txt`
  a.click()
  URL.revokeObjectURL(url)
  notificationStore.notifyInfo('Fichier exporté')
}

const useText = (item) => {
  generatedText.value = item.content
  form.value.topic = item.topic
  form.value.type = item.type || 'social'
  notificationStore.notifySuccess('Texte chargé dans l\'éditeur')
}

const deleteText = async (id) => {
  if (!confirm('Supprimer ce texte ?')) return

  try {
    await aiService.deleteText(id)
    await loadHistory()
    notificationStore.notifySuccess('Texte supprimé avec succès')
  } catch (error) {
    console.error('Erreur suppression:', error)
    notificationStore.notifyError('Erreur lors de la suppression')
  }
}

onMounted(() => {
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
  border-color: rgba(34, 197, 94, 0.3);
}

/* Type buttons */
.type-btn-active {
  background: linear-gradient(135deg, #22c55e, #16a34a);
  color: white;
  box-shadow: 0 5px 15px -5px rgba(34, 197, 94, 0.4);
}

.type-btn-inactive {
  background: rgba(255, 255, 255, 0.05);
  color: #a1a1aa;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.type-btn-inactive:hover {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

/* Length buttons */
.length-btn-active {
  background: linear-gradient(135deg, #22c55e, #16a34a);
  color: white;
}

.length-btn-inactive {
  background: rgba(255, 255, 255, 0.05);
  color: #a1a1aa;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.length-btn-inactive:hover {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

/* Credit Card */
.credit-card {
  background: linear-gradient(135deg, rgba(34, 197, 94, 0.1), rgba(22, 163, 74, 0.1));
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

/* Text Card */
.text-card {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
}

/* Prose custom */
.prose-custom {
  font-size: 0.95rem;
  line-height: 1.6;
}

/* History Item */
.history-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  transition: all 0.3s ease;
}

.history-item:hover {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(34, 197, 94, 0.3);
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

/* Icon Buttons */
.icon-btn {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #a1a1aa;
  transition: all 0.3s ease;
  cursor: pointer;
}

.icon-btn:hover {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
  border-color: rgba(34, 197, 94, 0.3);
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
  transition: all 0.3s ease;
  cursor: pointer;
}

.icon-btn-sm:hover {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
  border-color: rgba(34, 197, 94, 0.3);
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
  border-color: #22c55e;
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

/* Button styles */
.btn-primary {
  padding: 12px 24px;
  background: linear-gradient(135deg, #22c55e, #16a34a);
  border: none;
  border-radius: 12px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px -5px rgba(34, 197, 94, 0.4);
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

/* Bounce animation */
@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-6px);
  }
}

.animate-bounce {
  animation: bounce 0.6s infinite;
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
  background: rgba(34, 197, 94, 0.5);
  border-radius: 10px;
}

.custom-scroll::-webkit-scrollbar-thumb:hover {
  background: rgba(34, 197, 94, 0.8);
}

/* Line clamp */
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Result container */
.result-container {
  min-height: 400px;
  display: flex;
  flex-direction: column;
}

/* Responsive */
@media (max-width: 640px) {
  .grid-cols-4 {
    grid-template-columns: repeat(2, 1fr);
  }

  .grid-cols-3 {
    grid-template-columns: 1fr;
  }

  .btn-primary, .btn-secondary {
    padding: 10px 16px;
    font-size: 14px;
  }
}
</style>
