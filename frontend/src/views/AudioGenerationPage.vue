<!-- frontend/src/pages/AudioGenerationPage.vue -->
<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex justify-between items-center flex-wrap gap-4">
      <div>
        <h1 class="text-3xl font-bold text-white">🎤 Voice-Gen Studio</h1>
        <p class="text-gray-400 mt-1">Service IA de traitement audio et vocal</p>
      </div>
      <div class="flex items-center gap-3">
        <div class="badge text-green-500 bg-green-500/10 border-green-500/20">
          <span class="relative flex h-2 w-2 mr-2">
            <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-500 opacity-75"></span>
            <span class="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
          </span>
          Service actif
        </div>
        <div class="glass rounded-xl px-4 py-2">
          <span class="text-primary-400 font-semibold">🔊 {{ creditsStore.credits }} crédits</span>
        </div>
      </div>
    </div>

    <!-- Tabs -->
    <div class="border-b border-white/10">
      <div class="flex flex-wrap gap-2 mb-4">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          @click="activeTab = tab.id"
          :class="activeTab === tab.id ? 'tab-active' : 'tab-inactive'"
          class="px-5 py-2.5 rounded-xl font-medium transition-all duration-200"
        >
          <span class="mr-2">{{ tab.icon }}</span>
          {{ tab.name }}
        </button>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Panneau de contrôle -->
      <div class="card p-6">

        <!-- TEXT-TO-SPEECH -->
        <div v-if="activeTab === 'tts'">
          <h2 class="text-xl font-semibold text-white mb-4">🔊 Text-to-Speech</h2>

          <div class="mb-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">📝 Texte à convertir</label>
            <textarea
              v-model="ttsForm.text"
              rows="5"
              class="input resize-none"
              placeholder="Entrez le texte que vous souhaitez convertir en voix off..."
            ></textarea>
            <div class="flex justify-between mt-1">
              <p class="text-xs text-gray-500">{{ ttsForm.text.length }} / 5000 caractères</p>
              <p class="text-xs text-gray-500">~ {{ Math.ceil(ttsForm.text.length / 10) }} secondes</p>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4 mb-4">
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">🗣️ Type de voix</label>
              <select v-model="ttsForm.voiceType" class="input">
                <option value="default">Voix standard</option>
                <option value="cloned">Voix clonée</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">🎚️ Qualité</label>
              <select v-model="ttsForm.quality" class="input">
                <option value="standard">Standard (10 crédits)</option>
                <option value="hd">HD (15 crédits)</option>
              </select>
            </div>
          </div>

          <!-- Sélecteur de voix standard -->
          <div v-if="ttsForm.voiceType === 'default'" class="mb-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">🎙️ Choisir une voix</label>
            <div v-if="voicesLoading" class="flex justify-center py-8">
              <div class="spinner"></div>
            </div>
            <div v-else class="space-y-2 max-h-64 overflow-y-auto custom-scroll pr-2">
              <div
                v-for="voice in voices"
                :key="voice.id"
                @click="ttsForm.voice = voice.id"
                class="voice-card p-3 rounded-xl cursor-pointer transition-all"
                :class="ttsForm.voice === voice.id ? 'active' : ''"
              >
                <div class="flex justify-between items-center">
                  <div>
                    <p class="font-medium text-white">{{ voice.name }}</p>
                    <p class="text-xs text-gray-500">{{ voice.gender }} • {{ voice.language }}</p>
                  </div>
                  <button @click.stop="previewVoice(voice.id)" class="btn-outline-sm">
                    ▶️ Écouter
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- Sélecteur de voix clonées -->
          <div v-if="ttsForm.voiceType === 'cloned'" class="mb-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">🎙️ Voix clonée</label>
            <div v-if="clonedVoicesLoading" class="flex justify-center py-8">
              <div class="spinner"></div>
            </div>
            <div v-else-if="clonedVoices.length === 0" class="text-center py-8 text-gray-500 glass rounded-xl">
              <span class="text-4xl block mb-2">🎭</span>
              <p>Aucune voix clonée</p>
              <p class="text-xs mt-1">Allez dans l'onglet "Clonage Vocal" pour en créer</p>
            </div>
            <div v-else class="space-y-2">
              <div
                v-for="voice in clonedVoices"
                :key="voice.id"
                class="voice-card p-3 rounded-xl cursor-pointer transition-all"
                :class="selectedClonedVoiceId === voice.voice_id ? 'active' : ''"
              >
                <div class="flex justify-between items-center">
                  <div class="flex-1" @click="selectClonedVoice(voice)">
                    <p class="font-medium text-white">{{ voice.name }}</p>
                    <p class="text-xs text-gray-500">Voix personnalisée</p>
                    <p class="text-xs text-gray-500">Créée le {{ formatDate(voice.created_at) }}</p>
                  </div>
                  <div class="flex gap-2">
                    <button @click="testClonedVoice(voice.voice_id)" class="btn-outline-sm">
                      ▶️ Tester
                    </button>
                    <button @click="deleteClonedVoice(voice)" class="btn-danger-sm">
                      🗑️ Supprimer
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="credit-card rounded-xl p-4 mb-4">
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
            @click="generateTTS"
            :disabled="isGenerating || !ttsForm.text || creditsStore.credits < estimatedCost"
            class="btn-primary w-full"
          >
            <span v-if="isGenerating" class="inline-flex items-center justify-center gap-2">
              <span class="spinner !w-5 !h-5"></span>
              Génération en cours...
            </span>
            <span v-else>🎙️ Générer l'audio</span>
          </button>
        </div>

        <!-- CLONAGE VOCAL -->
        <div v-if="activeTab === 'clone'">
          <h2 class="text-xl font-semibold text-white mb-4">🎭 Clonage Vocal</h2>

          <div class="mb-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">📁 Fichier audio (10-30s recommandé)</label>
            <input
              type="file"
              ref="cloneFileInput"
              accept="audio/*"
              @change="handleCloneFile"
              class="input file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-purple-500 file:text-white hover:file:bg-purple-600 cursor-pointer"
            />
            <p class="text-xs text-gray-500 mt-1">Formats supportés: MP3, WAV, M4A, OGG (Max 10MB)</p>
          </div>

          <div class="mb-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">🏷️ Nom de la voix</label>
            <input
              v-model="cloneForm.voiceName"
              type="text"
              class="input"
              placeholder="Ex: MaVoix_01"
            />
          </div>

          <div class="credit-card rounded-xl p-4 mb-4">
            <div class="flex justify-between items-center">
              <span class="text-gray-300">Coût :</span>
              <span class="text-2xl font-bold text-purple-400">50 crédits</span>
            </div>
            <p class="text-xs text-gray-500 mt-1">Le clonage vocal nécessite plus de ressources IA</p>
          </div>

          <div v-if="cloneErrorMessage" class="error-message">
            {{ cloneErrorMessage }}
          </div>

          <button
            @click="uploadVoiceClone"
            :disabled="isCloning || !cloneForm.audioFile || !cloneForm.voiceName || creditsStore.credits < 50"
            class="btn-primary w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
          >
            <span v-if="isCloning" class="inline-flex items-center gap-2">
              <span class="spinner !w-5 !h-5"></span>
              Clonage en cours...
            </span>
            <span v-else>🎭 Cloner cette voix</span>
          </button>

          <!-- Liste des voix clonées -->
          <div v-if="clonedVoices.length > 0" class="mt-6 pt-6 border-t border-white/10">
            <h3 class="font-semibold text-white mb-3">📀 Mes voix clonées</h3>
            <div class="space-y-2">
              <div v-for="voice in clonedVoices" :key="voice.id" class="voice-card p-3 rounded-xl">
                <div class="flex justify-between items-center">
                  <div>
                    <p class="font-medium text-white">{{ voice.name }}</p>
                    <p class="text-xs text-gray-500">Créée le {{ formatDate(voice.created_at) }}</p>
                  </div>
                  <div class="flex gap-2">
                    <button @click="testClonedVoice(voice.voice_id)" class="btn-outline-sm">
                      ▶️ Tester
                    </button>
                    <button @click="deleteClonedVoice(voice)" class="btn-danger-sm">
                      🗑️ Supprimer
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- SPEECH-TO-TEXT -->
        <div v-if="activeTab === 'stt'">
          <h2 class="text-xl font-semibold text-white mb-4">🎤 Speech-to-Text</h2>

          <div class="mb-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">📁 Fichier audio</label>
            <input
              type="file"
              ref="sttFileInput"
              accept="audio/*"
              @change="handleSttFile"
              class="input file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-green-500 file:text-white hover:file:bg-green-600 cursor-pointer"
            />
          </div>

          <div class="credit-card rounded-xl p-4 mb-4">
            <div class="flex justify-between items-center">
              <span class="text-gray-300">Coût :</span>
              <span class="text-2xl font-bold text-green-400">5 crédits</span>
            </div>
          </div>

          <div v-if="sttErrorMessage" class="error-message">
            {{ sttErrorMessage }}
          </div>

          <button
            @click="transcribeAudio"
            :disabled="isTranscribing || !sttForm.audioFile"
            class="btn-primary w-full bg-gradient-to-r from-green-600 to-teal-600 hover:from-green-700 hover:to-teal-700"
          >
            <span v-if="isTranscribing" class="inline-flex items-center gap-2">
              <span class="spinner !w-5 !h-5"></span>
              Transcription...
            </span>
            <span v-else>📝 Transcrire l'audio</span>
          </button>
        </div>

        <!-- NETTOYAGE AUDIO -->
        <div v-if="activeTab === 'clean'">
          <h2 class="text-xl font-semibold text-white mb-4">🧹 Nettoyage Audio</h2>

          <div class="mb-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">📁 Audio à nettoyer</label>
            <input
              type="file"
              ref="cleanFileInput"
              accept="audio/*"
              @change="handleCleanFile"
              class="input file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-500 file:text-white hover:file:bg-blue-600 cursor-pointer"
            />
            <p class="text-xs text-gray-500 mt-1">Supprime le bruit de fond, l'écho et améliore la qualité</p>
          </div>

          <div v-if="cleanForm.audioFile" class="mb-4">
            <p class="text-sm font-medium text-gray-300 mb-2">Audio original :</p>
            <audio :src="cleanOriginalUrl" controls class="w-full rounded-lg"></audio>
          </div>

          <div class="credit-card rounded-xl p-4 mb-4">
            <div class="flex justify-between items-center">
              <span class="text-gray-300">Coût :</span>
              <span class="text-2xl font-bold text-blue-400">3 crédits</span>
            </div>
          </div>

          <div v-if="cleanErrorMessage" class="error-message">
            {{ cleanErrorMessage }}
          </div>

          <button
            @click="cleanAudio"
            :disabled="isCleaning || !cleanForm.audioFile"
            class="btn-primary w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700"
          >
            <span v-if="isCleaning" class="inline-flex items-center gap-2">
              <span class="spinner !w-5 !h-5"></span>
              Nettoyage...
            </span>
            <span v-else>🧹 Nettoyer l'audio</span>
          </button>
        </div>
      </div>

      <!-- Panneau de résultat -->
      <div class="card p-6">
        <div class="flex justify-between items-center mb-4">
          <h2 class="text-xl font-semibold text-white">✨ Résultat</h2>
          <div class="flex gap-2">
            <button v-if="resultAudioUrl" @click="downloadAudio" class="icon-btn" title="Télécharger">
              📥
            </button>
            <button v-if="resultText" @click="copyResult" class="icon-btn" title="Copier">
              📋
            </button>
          </div>
        </div>

        <div v-if="resultAudioUrl" class="space-y-4">
          <div class="glass rounded-xl p-6 text-center">
            <div class="relative inline-block">
              <div class="w-20 h-20 gradient-bg rounded-full flex items-center justify-center mx-auto mb-4 animate-pulse">
                <span class="text-3xl">🎵</span>
              </div>
            </div>
            <audio :src="resultAudioUrl" controls class="w-full rounded-lg"></audio>
            <p class="text-xs text-green-400 mt-2">✅ Audio généré avec succès !</p>
          </div>
          <div class="flex gap-3">
            <button @click="downloadAudio" class="btn-primary flex-1">📥 Télécharger</button>
            <button @click="copyAudioLink" class="btn-secondary flex-1">🔗 Copier lien</button>
          </div>
        </div>

        <div v-if="resultText" class="glass rounded-xl p-6">
          <div class="flex items-start gap-3">
            <span class="text-2xl">📝</span>
            <div class="flex-1">
              <p class="text-sm font-medium text-gray-400 mb-1">Texte transcrit :</p>
              <p class="whitespace-pre-wrap text-gray-200">{{ resultText }}</p>
            </div>
          </div>
          <div class="mt-4 flex gap-3">
            <button @click="useTextForTTS" class="btn-primary flex-1">🔊 Convertir en voix</button>
            <button @click="copyResult" class="btn-secondary flex-1">📋 Copier</button>
          </div>
        </div>

        <div v-if="isGenerating || isTranscribing || isCleaning || isCloning" class="h-64 flex flex-col items-center justify-center text-center">
          <div class="spinner !w-16 !h-16 border-4 border-primary-500 border-t-transparent"></div>
          <p class="text-gray-400 mt-4">Traitement en cours...</p>
          <p class="text-xs text-gray-500 mt-2">Cela peut prendre quelques secondes</p>
        </div>

        <div v-if="!resultAudioUrl && !resultText && !isGenerating && !isTranscribing && !isCleaning && !isCloning && !errorMessage" class="h-64 flex flex-col items-center justify-center text-center">
          <div class="w-24 h-24 glass rounded-2xl flex items-center justify-center mb-4">
            <span class="text-5xl">🎧</span>
          </div>
          <p class="text-gray-400">Le résultat apparaîtra ici</p>
          <p class="text-xs text-gray-500 mt-1">Générez un audio, transcrivez ou nettoyez un fichier</p>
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

// Tabs
const activeTab = ref('tts')
const tabs = [
  { id: 'tts', name: 'Text-to-Speech', icon: '🔊' },
  { id: 'clone', name: 'Clonage Vocal', icon: '🎭' },
  { id: 'stt', name: 'Speech-to-Text', icon: '🎤' },
  { id: 'clean', name: 'Nettoyage Audio', icon: '🧹' }
]

// TTS
const ttsForm = ref({
  text: 'Bonjour et bienvenue sur notre plateforme de marketing IA.',
  voice: 'fr-FR-DeniseNeural',
  voiceType: 'default',
  customVoiceId: null,
  quality: 'standard'
})

// Clone
const cloneForm = ref({
  audioFile: null,
  voiceName: ''
})
const cloneFileInput = ref(null)

// STT
const sttForm = ref({
  audioFile: null
})
const sttFileInput = ref(null)

// Clean
const cleanForm = ref({
  audioFile: null
})
const cleanFileInput = ref(null)
const cleanOriginalUrl = ref('')

// États
const isGenerating = ref(false)
const isCloning = ref(false)
const isTranscribing = ref(false)
const isCleaning = ref(false)

const voices = ref([])
const voicesLoading = ref(false)
const clonedVoices = ref([])
const clonedVoicesLoading = ref(false)
const selectedClonedVoiceId = ref(null)

const resultAudioUrl = ref('')
const resultText = ref('')
const errorMessage = ref('')
const cloneErrorMessage = ref('')
const sttErrorMessage = ref('')
const cleanErrorMessage = ref('')

const estimatedCost = computed(() => {
  return ttsForm.value.quality === 'standard' ? 10 : 15
})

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
    return d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' })
  }
}

// Charger les voix
const loadVoices = async () => {
  voicesLoading.value = true
  try {
    const result = await aiService.getVoices()
    voices.value = result.voices || []
    if (voices.value.length > 0 && !ttsForm.value.voice) {
      ttsForm.value.voice = voices.value[0].id
    }
  } catch (error) {
    console.error('Erreur chargement voix:', error)
    voices.value = []
    window.toast?.error('Erreur', 'Impossible de charger les voix')
  } finally {
    voicesLoading.value = false
  }
}

const loadClonedVoices = async () => {
  clonedVoicesLoading.value = true
  try {
    const result = await aiService.getClonedVoices()
    clonedVoices.value = result.voices || []
  } catch (error) {
    console.error('Erreur chargement voix clonées:', error)
    clonedVoices.value = []
    window.toast?.error('Erreur', 'Impossible de charger les voix clonées')
  } finally {
    clonedVoicesLoading.value = false
  }
}

const selectClonedVoice = (voice) => {
  selectedClonedVoiceId.value = voice.voice_id
  ttsForm.value.customVoiceId = voice.voice_id
  ttsForm.value.voice = voice.voice_id
  window.toast?.success('Voix sélectionnée', `Voix "${voice.name}" sélectionnée avec succès`)
}

const previewVoice = async (voiceId) => {
  try {
    const result = await aiService.generateVoice({
      text: 'Test de voix.',
      voice: voiceId,
      voiceType: 'default'
    })
    if (result.audio_url) {
      const fullUrl = result.audio_url.startsWith('http') ? result.audio_url : `http://127.0.0.1:8000${result.audio_url}`
      new Audio(fullUrl).play()
      window.toast?.info('Test vocal', 'Lecture du test en cours...')
    }
  } catch (error) {
    console.error('Erreur prévisualisation:', error)
    window.toast?.error('Erreur', 'Impossible de lire la voix de test')
  }
}

const testClonedVoice = async (voiceId) => {
  try {
    const result = await aiService.generateVoice({
      text: 'Test de ma voix clonée.',
      voice: voiceId,
      voiceType: 'cloned',
      customVoiceId: voiceId
    })
    if (result.audio_url) {
      const fullUrl = result.audio_url.startsWith('http') ? result.audio_url : `http://127.0.0.1:8000${result.audio_url}`
      new Audio(fullUrl).play()
      window.toast?.info('Test vocal', 'Test de la voix clonée en cours...')
    }
  } catch (error) {
    console.error('Erreur test voix clonée:', error)
    window.toast?.error('Erreur', 'Impossible de tester la voix clonée')
  }
}

// TTS avec notifications
const generateTTS = async () => {
  if (!ttsForm.value.text) {
    errorMessage.value = 'Veuillez entrer un texte'
    window.toast?.warning('Attention', 'Veuillez entrer un texte')
    return
  }

  if (creditsStore.credits < estimatedCost.value) {
    errorMessage.value = `Crédits insuffisants. Besoin de ${estimatedCost.value} crédits.`
    window.toast?.warning('Crédits insuffisants', errorMessage.value)
    notificationStore.notifyLowCredits(creditsStore.credits)
    return
  }

  isGenerating.value = true
  resultAudioUrl.value = ''
  errorMessage.value = ''

  try {
    window.toast?.info('Génération audio', 'Génération de l\'audio en cours...')
    notificationStore.notifyGenerationStarted('voice', Date.now())

    const result = await aiService.generateVoice({
      text: ttsForm.value.text,
      voice: ttsForm.value.voice,
      voiceType: ttsForm.value.voiceType,
      customVoiceId: ttsForm.value.customVoiceId
    })

    if (result.audio_url) {
      const fullUrl = result.audio_url.startsWith('http') ? result.audio_url : `http://127.0.0.1:8000${result.audio_url}`
      resultAudioUrl.value = fullUrl
      await creditsStore.fetchCredits()

      window.toast?.success('Audio généré', 'Votre audio a été créé avec succès !')
      notificationStore.notifyGenerationCompleted('voice', result.id, { url: fullUrl })
    } else if (result.error) {
      errorMessage.value = result.error
      window.toast?.error('Erreur', result.error)
      notificationStore.notifyGenerationFailed('voice', null, result.error)
    }
  } catch (error) {
    console.error('Erreur TTS:', error)
    errorMessage.value = error.response?.data?.error || 'Erreur lors de la génération'
    window.toast?.error('Erreur', errorMessage.value)
    notificationStore.notifyGenerationFailed('voice', null, errorMessage.value)
  } finally {
    isGenerating.value = false
  }
}

// Clonage
const handleCloneFile = (event) => {
  cloneForm.value.audioFile = event.target.files[0]
  cloneErrorMessage.value = ''
  if (cloneForm.value.audioFile) {
    window.toast?.info('Fichier sélectionné', `${cloneForm.value.audioFile.name} - ${(cloneForm.value.audioFile.size / 1024 / 1024).toFixed(2)} MB`)
  }
}

const uploadVoiceClone = async () => {
  if (!cloneForm.value.audioFile) {
    cloneErrorMessage.value = 'Veuillez sélectionner un fichier audio'
    window.toast?.warning('Attention', 'Veuillez sélectionner un fichier audio')
    return
  }

  if (!cloneForm.value.voiceName) {
    cloneErrorMessage.value = 'Veuillez donner un nom à cette voix'
    window.toast?.warning('Attention', 'Veuillez donner un nom à cette voix')
    return
  }

  if (creditsStore.credits < 50) {
    cloneErrorMessage.value = 'Crédits insuffisants. Besoin de 50 crédits.'
    window.toast?.warning('Crédits insuffisants', cloneErrorMessage.value)
    notificationStore.notifyLowCredits(creditsStore.credits)
    return
  }

  isCloning.value = true
  cloneErrorMessage.value = ''

  try {
    window.toast?.info('Clonage vocal', 'Clonage de la voix en cours... Cela peut prendre quelques secondes')
    notificationStore.notifyGenerationStarted('clone', Date.now())

    const result = await aiService.cloneVoice(cloneForm.value.audioFile, cloneForm.value.voiceName)

    if (result.success) {
      window.toast?.success('Succès', `Voix "${cloneForm.value.voiceName}" clonée avec succès !`)

      cloneForm.value = { audioFile: null, voiceName: '' }
      if (cloneFileInput.value) cloneFileInput.value.value = ''
      await loadClonedVoices()
      await creditsStore.fetchCredits()

      notificationStore.notifyGenerationCompleted('clone', result.voice_id, { name: cloneForm.value.voiceName })
    } else {
      cloneErrorMessage.value = result.error || 'Erreur lors du clonage'
      window.toast?.error('Erreur', cloneErrorMessage.value)
      notificationStore.notifyGenerationFailed('clone', null, cloneErrorMessage.value)
    }
  } catch (error) {
    console.error('Erreur clonage:', error)
    cloneErrorMessage.value = error.response?.data?.error || 'Erreur lors du clonage'
    window.toast?.error('Erreur', cloneErrorMessage.value)
    notificationStore.notifyGenerationFailed('clone', null, cloneErrorMessage.value)
  } finally {
    isCloning.value = false
  }
}

// Supprimer une voix clonée
const deleteClonedVoice = async (voice) => {
  if (!confirm(`Voulez-vous vraiment supprimer la voix "${voice.name}" ? Cette action est irréversible.`)) {
    return
  }

  try {
    const result = await aiService.deleteClonedVoice(voice.id)

    if (result.success) {
      window.toast?.success('Supprimé', `Voix "${voice.name}" supprimée avec succès !`)

      await loadClonedVoices()

      if (selectedClonedVoiceId.value === voice.voice_id) {
        selectedClonedVoiceId.value = null
        ttsForm.value.customVoiceId = null
        ttsForm.value.voice = voices.value[0]?.id || 'fr-FR-DeniseNeural'
      }

      await creditsStore.fetchCredits()
    } else {
      window.toast?.error('Erreur', 'Erreur lors de la suppression')
    }
  } catch (error) {
    console.error('Erreur suppression:', error)
    window.toast?.error('Erreur', error.response?.data?.error || 'Erreur lors de la suppression')
  }
}

// STT
const handleSttFile = (event) => {
  sttForm.value.audioFile = event.target.files[0]
  sttErrorMessage.value = ''
  if (sttForm.value.audioFile) {
    window.toast?.info('Fichier sélectionné', `${sttForm.value.audioFile.name} - ${(sttForm.value.audioFile.size / 1024 / 1024).toFixed(2)} MB`)
  }
}

const transcribeAudio = async () => {
  if (!sttForm.value.audioFile) {
    sttErrorMessage.value = 'Veuillez sélectionner un fichier audio'
    window.toast?.warning('Attention', 'Veuillez sélectionner un fichier audio')
    return
  }

  if (creditsStore.credits < 5) {
    sttErrorMessage.value = 'Crédits insuffisants. Besoin de 5 crédits.'
    window.toast?.warning('Crédits insuffisants', sttErrorMessage.value)
    notificationStore.notifyLowCredits(creditsStore.credits)
    return
  }

  isTranscribing.value = true
  resultText.value = ''
  sttErrorMessage.value = ''

  try {
    window.toast?.info('Transcription', 'Transcription de l\'audio en cours...')
    notificationStore.notifyGenerationStarted('transcription', Date.now())

    const result = await aiService.transcribeAudio(sttForm.value.audioFile)

    if (result.transcript) {
      resultText.value = result.transcript
      await creditsStore.fetchCredits()

      window.toast?.success('Transcription terminée', 'Le texte a été transcrit avec succès')
      notificationStore.notifyGenerationCompleted('transcription', result.id, { text: result.transcript })
    } else {
      sttErrorMessage.value = result.error || 'Erreur lors de la transcription'
      window.toast?.error('Erreur', sttErrorMessage.value)
      notificationStore.notifyGenerationFailed('transcription', null, sttErrorMessage.value)
    }
  } catch (error) {
    console.error('Erreur transcription:', error)
    sttErrorMessage.value = error.response?.data?.error || 'Erreur lors de la transcription'
    window.toast?.error('Erreur', sttErrorMessage.value)
    notificationStore.notifyGenerationFailed('transcription', null, sttErrorMessage.value)
  } finally {
    isTranscribing.value = false
  }
}

// Nettoyage
const handleCleanFile = (event) => {
  const file = event.target.files[0]
  if (file) {
    cleanForm.value.audioFile = file
    cleanOriginalUrl.value = URL.createObjectURL(file)
    cleanErrorMessage.value = ''
    window.toast?.info('Fichier sélectionné', `${file.name} - ${(file.size / 1024 / 1024).toFixed(2)} MB`)
  }
}

const cleanAudio = async () => {
  if (!cleanForm.value.audioFile) {
    cleanErrorMessage.value = 'Veuillez sélectionner un fichier audio'
    window.toast?.warning('Attention', 'Veuillez sélectionner un fichier audio')
    return
  }

  if (creditsStore.credits < 3) {
    cleanErrorMessage.value = 'Crédits insuffisants. Besoin de 3 crédits.'
    window.toast?.warning('Crédits insuffisants', cleanErrorMessage.value)
    notificationStore.notifyLowCredits(creditsStore.credits)
    return
  }

  isCleaning.value = true
  resultAudioUrl.value = ''
  cleanErrorMessage.value = ''

  try {
    window.toast?.info('Nettoyage audio', 'Nettoyage de l\'audio en cours...')
    notificationStore.notifyGenerationStarted('clean', Date.now())

    const result = await aiService.cleanAudio(cleanForm.value.audioFile)

    if (result.audio_url) {
      const fullUrl = result.audio_url.startsWith('http') ? result.audio_url : `http://127.0.0.1:8000${result.audio_url}`
      resultAudioUrl.value = fullUrl
      await creditsStore.fetchCredits()

      window.toast?.success('Audio nettoyé', 'L\'audio a été nettoyé avec succès')
      notificationStore.notifyGenerationCompleted('clean', result.id, { url: fullUrl })
    } else {
      cleanErrorMessage.value = result.error || 'Erreur lors du nettoyage'
      window.toast?.error('Erreur', cleanErrorMessage.value)
      notificationStore.notifyGenerationFailed('clean', null, cleanErrorMessage.value)
    }
  } catch (error) {
    console.error('Erreur nettoyage:', error)
    cleanErrorMessage.value = error.response?.data?.error || 'Erreur lors du nettoyage'
    window.toast?.error('Erreur', cleanErrorMessage.value)
    notificationStore.notifyGenerationFailed('clean', null, cleanErrorMessage.value)
  } finally {
    isCleaning.value = false
  }
}

// Utilitaires
const downloadAudio = () => {
  if (resultAudioUrl.value) {
    window.open(resultAudioUrl.value, '_blank')
    window.toast?.info('Téléchargement', 'Le téléchargement va commencer...')
  }
}

const copyAudioLink = () => {
  if (resultAudioUrl.value) {
    navigator.clipboard.writeText(resultAudioUrl.value)
    window.toast?.success('Lien copié', 'Le lien a été copié dans le presse-papier')
  }
}

const copyResult = () => {
  if (resultText.value) {
    navigator.clipboard.writeText(resultText.value)
    window.toast?.success('Texte copié', 'Le texte a été copié dans le presse-papier')
  }
}

const useTextForTTS = () => {
  if (resultText.value) {
    activeTab.value = 'tts'
    ttsForm.value.text = resultText.value
    resultText.value = ''
    window.toast?.success('Texte transféré', 'Le texte a été transféré vers Text-to-Speech')
  }
}

// Initialisation
onMounted(() => {
  loadVoices()
  loadClonedVoices()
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

/* Tabs */
.tab-active {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white;
  box-shadow: 0 5px 15px -5px rgba(59, 130, 246, 0.4);
}

.tab-inactive {
  background: rgba(255, 255, 255, 0.05);
  color: #a1a1aa;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.tab-inactive:hover {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

/* Badge */
.badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 40px;
  font-size: 13px;
  font-weight: 500;
}

/* Voice Cards */
.voice-card {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.3s ease;
}

.voice-card:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(59, 130, 246, 0.3);
}

.voice-card.active {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.15), rgba(139, 92, 246, 0.15));
  border-color: #3b82f6;
}

/* Credit Card */
.credit-card {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(139, 92, 246, 0.1));
  border: 1px solid rgba(255, 255, 255, 0.05);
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
  border-color: #3b82f6;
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
  box-shadow: 0 10px 25px -5px rgba(59, 130, 246, 0.4);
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

.btn-outline-sm {
  padding: 4px 10px;
  background: transparent;
  border: 1px solid rgba(59, 130, 246, 0.5);
  border-radius: 8px;
  color: #3b82f6;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-outline-sm:hover {
  background: rgba(59, 130, 246, 0.1);
  border-color: #3b82f6;
}

.btn-danger-sm {
  padding: 4px 10px;
  background: rgba(239, 68, 68, 0.15);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 8px;
  color: #ef4444;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-danger-sm:hover {
  background: rgba(239, 68, 68, 0.3);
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

/* Icon Button */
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
  background: rgba(59, 130, 246, 0.2);
  color: white;
  border-color: rgba(59, 130, 246, 0.3);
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

/* Gradient background */
.gradient-bg {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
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

/* Responsive */
@media (max-width: 640px) {
  .btn-primary, .btn-secondary {
    padding: 10px 16px;
    font-size: 14px;
  }
}
</style>
