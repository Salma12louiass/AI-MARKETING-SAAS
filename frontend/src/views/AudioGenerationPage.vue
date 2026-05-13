<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex justify-between items-center">
      <div>
        <h1 class="text-3xl font-bold">🎤 Voice-Gen Studio</h1>
        <p class="text-gray-600 mt-1">Service IA de traitement audio et vocal</p>
      </div>
      <div class="flex items-center space-x-3">
        <div class="bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm">
          🟢 Service actif
        </div>
        <div class="bg-orange-50 dark:bg-orange-900/20 px-4 py-2 rounded-lg">
          <span class="text-orange-600 font-semibold">🔊 89 crédits restants</span>
        </div>
      </div>
    </div>

    <!-- Tabs principales -->
    <div class="border-b border-gray-200 dark:border-dark-300">
      <div class="flex space-x-2 mb-4">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          @click="activeTab = tab.id"
          :class="activeTab === tab.id ? 'gradient-bg text-white' : 'bg-gray-100 dark:bg-dark-100 text-gray-700'"
          class="px-6 py-2 rounded-lg font-medium transition-all"
        >
          <span class="mr-2">{{ tab.icon }}</span>
          {{ tab.name }}
        </button>
      </div>
    </div>

    <!-- Contenu dynamique -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Panneau de contrôle -->
      <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
        <!-- TTS Panel -->
        <div v-if="activeTab === 'tts'">
          <h2 class="text-xl font-semibold mb-4">🔊 Text-to-Speech</h2>
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium mb-2">📝 Texte à convertir</label>
              <textarea
                v-model="ttsForm.text"
                rows="5"
                class="w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-primary-500"
                placeholder="Entrez le texte que vous souhaitez convertir en voix off..."
              ></textarea>
              <p class="text-xs text-gray-500 mt-1">{{ ttsForm.text.length }} caractères</p>
            </div>
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium mb-2">🗣️ Voix</label>
                <select v-model="ttsForm.voice" class="w-full px-4 py-2 border rounded-xl">
                  <option v-for="voice in voices" :key="voice.name" :value="voice.name">
                    {{ voice.name }} - {{ voice.gender }} ({{ voice.language }})
                  </option>
                </select>
              </div>
              <div>
                <label class="block text-sm font-medium mb-2">🎚️ Type de voix</label>
                <select v-model="ttsForm.voiceType" class="w-full px-4 py-2 border rounded-xl">
                  <option value="default">Voix par défaut</option>
                  <option value="cloned">Voix clonée</option>
                </select>
              </div>
            </div>
            <div v-if="ttsForm.voiceType === 'cloned' && clonedVoices.length > 0">
              <label class="block text-sm font-medium mb-2">🎭 Choisir une voix clonée</label>
              <select v-model="ttsForm.clonedVoiceId" class="w-full px-4 py-2 border rounded-xl">
                <option v-for="voice in clonedVoices" :key="voice.id" :value="voice.id">
                  {{ voice.name }} ({{ voice.speaker_name }})
                </option>
              </select>
            </div>
            <button
              @click="generateTTS"
              :disabled="!ttsForm.text || isGenerating"
              class="w-full py-3 gradient-bg text-white rounded-xl font-semibold hover:shadow-lg disabled:opacity-50"
            >
              {{ isGenerating ? '🎵 Génération...' : '🎙️ Générer l\'audio' }}
            </button>
          </div>
        </div>

        <!-- Voice Cloning Panel -->
        <div v-if="activeTab === 'clone'">
          <h2 class="text-xl font-semibold mb-4">🎭 Clonage Vocal</h2>
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium mb-2">📁 Fichier audio (10-30s recommandé)</label>
              <input
                type="file"
                ref="cloneFileInput"
                accept="audio/*"
                @change="handleCloneFile"
                class="w-full px-4 py-2 border rounded-xl"
              />
              <p class="text-xs text-gray-500 mt-1">WAV, MP3, M4A, OGG, FLAC</p>
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">🏷️ Nom de la voix</label>
              <input v-model="cloneForm.voiceName" type="text" class="w-full px-4 py-2 border rounded-xl" placeholder="Ex: MaVoix_01">
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">👤 Nom du speaker</label>
              <input v-model="cloneForm.speakerName" type="text" class="w-full px-4 py-2 border rounded-xl" placeholder="Ex: Jean Dupont">
            </div>
            <button
              @click="uploadVoiceClone"
              :disabled="!cloneForm.audioFile || isCloning"
              class="w-full py-3 bg-purple-600 text-white rounded-xl font-semibold hover:bg-purple-700 disabled:opacity-50"
            >
              {{ isCloning ? '🔄 Clonage en cours...' : '🎭 Cloner cette voix' }}
            </button>

            <!-- Liste des voix clonées -->
            <div v-if="clonedVoices.length > 0" class="mt-6 pt-6 border-t">
              <h3 class="font-semibold mb-3">📀 Voix clonées disponibles</h3>
              <div class="space-y-2">
                <div v-for="voice in clonedVoices" :key="voice.id" class="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                  <div>
                    <p class="font-medium">{{ voice.name }}</p>
                    <p class="text-xs text-gray-500">{{ voice.speaker_name }}</p>
                  </div>
                  <button @click="testClonedVoice(voice.id)" class="text-primary-600">▶️ Tester</button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- STT Panel (Speech-to-Text) -->
        <div v-if="activeTab === 'stt'">
          <h2 class="text-xl font-semibold mb-4">🎤 Speech-to-Text</h2>
          <div class="space-y-4">
            <div class="grid grid-cols-2 gap-4">
              <button
                @click="startRecording"
                :disabled="isRecording"
                class="py-3 bg-red-600 text-white rounded-xl font-semibold hover:bg-red-700"
              >
                🎙️ {{ isRecording ? 'Enregistrement...' : 'Commencer l\'enregistrement' }}
              </button>
              <button
                @click="stopRecording"
                :disabled="!isRecording"
                class="py-3 bg-gray-600 text-white rounded-xl font-semibold hover:bg-gray-700"
              >
                ⏹️ Arrêter
              </button>
            </div>
            <div class="text-center text-sm text-gray-500">
              {{ recordingTime }} secondes
            </div>
            <div class="border-t pt-4">
              <label class="block text-sm font-medium mb-2">📁 Ou uploader un fichier audio</label>
              <input
                type="file"
                ref="sttFileInput"
                accept="audio/*"
                @change="handleSttFile"
                class="w-full px-4 py-2 border rounded-xl"
              />
            </div>
            <button
              @click="transcribe"
              :disabled="!sttForm.audioFile && !recordedAudio"
              class="w-full py-3 bg-green-600 text-white rounded-xl font-semibold hover:bg-green-700"
            >
              📝 Transcrire
            </button>
          </div>
        </div>

        <!-- Audio Cleaning Panel -->
        <div v-if="activeTab === 'clean'">
          <h2 class="text-xl font-semibold mb-4">🧹 Nettoyage Audio</h2>
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium mb-2">📁 Audio à nettoyer (bruit, écho)</label>
              <input
                type="file"
                ref="cleanFileInput"
                accept="audio/*"
                @change="handleCleanFile"
                class="w-full px-4 py-2 border rounded-xl"
              />
            </div>
            <div v-if="cleanForm.audioFile">
              <audio :src="cleanOriginalUrl" controls class="w-full"></audio>
            </div>
            <button
              @click="cleanAudio"
              :disabled="!cleanForm.audioFile || isCleaning"
              class="w-full py-3 bg-blue-600 text-white rounded-xl font-semibold hover:bg-blue-700"
            >
              {{ isCleaning ? '🔄 Nettoyage...' : '🧹 Nettoyer l\'audio' }}
            </button>
          </div>
        </div>
      </div>

      <!-- Panneau de résultat -->
      <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
        <div class="flex justify-between items-center mb-4">
          <h2 class="text-xl font-semibold">✨ Résultat</h2>
          <div class="flex space-x-2">
            <button v-if="resultAudio" @click="downloadResult" class="text-gray-500 hover:text-gray-700">📥</button>
            <button v-if="resultText" @click="copyResult" class="text-gray-500 hover:text-gray-700">📋</button>
          </div>
        </div>

        <!-- Résultat audio -->
        <div v-if="resultAudio" class="space-y-4">
          <div class="bg-gray-100 dark:bg-dark-100 rounded-xl p-6 text-center">
            <span class="text-5xl animate-pulse block mb-4">🎵</span>
            <audio :src="resultAudioUrl" controls class="w-full"></audio>
          </div>
          <div class="flex space-x-3">
            <button @click="saveToLibrary" class="flex-1 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700">💾 Sauvegarder</button>
            <button @click="shareAudio" class="flex-1 py-2 border border-primary-600 text-primary-600 rounded-lg hover:bg-primary-50">📤 Partager</button>
          </div>
        </div>

        <!-- Résultat texte -->
        <div v-if="resultText" class="bg-gray-100 dark:bg-dark-100 rounded-xl p-6">
          <p class="whitespace-pre-wrap">{{ resultText }}</p>
          <div class="mt-4 flex space-x-3">
            <button @click="useTextForTTS" class="flex-1 py-2 bg-primary-600 text-white rounded-lg">🔊 Convertir en voix</button>
            <button @click="copyResult" class="flex-1 py-2 border rounded-lg">📋 Copier</button>
          </div>
        </div>

        <!-- Loading -->
        <div v-if="isLoading" class="h-96 flex flex-col items-center justify-center text-center">
          <div class="w-16 h-16 border-4 border-primary-600 border-t-transparent rounded-full animate-spin mb-4"></div>
          <p class="text-gray-500">Traitement en cours...</p>
        </div>

        <!-- Empty state -->
        <div v-if="!resultAudio && !resultText && !isLoading" class="h-96 flex flex-col items-center justify-center text-center">
          <span class="text-6xl mb-4">🎧</span>
          <p class="text-gray-500">Le résultat apparaîtra ici</p>
        </div>
      </div>
    </div>

    <!-- Historique -->
    <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
      <div class="flex justify-between items-center mb-4">
        <h2 class="text-xl font-semibold">📜 Historique des générations</h2>
        <button @click="clearHistory" class="text-sm text-red-500">Effacer</button>
      </div>
      <div v-if="history.length > 0" class="space-y-2">
        <div v-for="item in history.slice(0,5)" :key="item.id" class="flex items-center justify-between p-3 hover:bg-gray-50 rounded-lg">
          <div class="flex items-center space-x-3">
            <span class="text-2xl">{{ item.type === 'audio' ? '🎵' : '📝' }}</span>
            <div>
              <p class="text-sm font-medium">{{ item.name }}</p>
              <p class="text-xs text-gray-500">{{ item.date }}</p>
            </div>
          </div>
          <button @click="replayItem(item)" class="text-primary-600">▶️</button>
        </div>
      </div>
      <div v-else class="text-center py-8 text-gray-500">
        <p>Aucun historique</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import voiceGenService from '../services/voiceGenService'

// Tabs
const activeTab = ref('tts')
const tabs = [
  { id: 'tts', name: 'Text-to-Speech', icon: '🔊' },
  { id: 'clone', name: 'Clonage Vocal', icon: '🎭' },
  { id: 'stt', name: 'Speech-to-Text', icon: '🎤' },
  { id: 'clean', name: 'Nettoyage Audio', icon: '🧹' }
]

// États
const isGenerating = ref(false)
const isCloning = ref(false)
const isCleaning = ref(false)
const isLoading = ref(false)
const voices = ref([])
const clonedVoices = ref([])
const resultAudio = ref(null)
const resultAudioUrl = ref('')
const resultText = ref('')
const history = ref([])

// TTS Form
const ttsForm = ref({
  text: 'Bonjour et bienvenue sur notre plateforme de marketing IA. Découvrez comment nous pouvons transformer votre entreprise.',
  voice: 'fr-FR-DeniseNeural',
  voiceType: 'default',
  clonedVoiceId: null
})

// Clone Form
const cloneForm = ref({
  audioFile: null,
  voiceName: '',
  speakerName: ''
})
const cloneFileInput = ref(null)

// STT Form
const sttForm = ref({
  audioFile: null
})
const sttFileInput = ref(null)
const isRecording = ref(false)
const recordingTime = ref(0)
let mediaRecorder = null
let audioChunks = []
let recordingInterval = null
const recordedAudio = ref(null)

// Clean Form
const cleanForm = ref({
  audioFile: null
})
const cleanFileInput = ref(null)
const cleanOriginalUrl = ref('')

// Méthodes TTS
const generateTTS = async () => {
  if (!ttsForm.value.text) return

  isGenerating.value = true
  isLoading.value = true

  try {
    let audioBlob
    if (ttsForm.value.voiceType === 'cloned' && ttsForm.value.clonedVoiceId) {
      audioBlob = await voiceGenService.generateWithClonedVoice(
        ttsForm.value.text,
        ttsForm.value.clonedVoiceId
      )
    } else {
      audioBlob = await voiceGenService.generateTTS(
        ttsForm.value.text,
        ttsForm.value.voice,
        ttsForm.value.voiceType
      )
    }

    resultAudio.value = audioBlob
    resultAudioUrl.value = URL.createObjectURL(audioBlob)
    resultText.value = ''

    // Ajouter à l'historique
    history.value.unshift({
      id: Date.now(),
      type: 'audio',
      name: `TTS: ${ttsForm.value.text.substring(0, 30)}...`,
      date: new Date().toLocaleString(),
      audio: audioBlob
    })

  } catch (error) {
    console.error('Erreur TTS:', error)
    alert('Erreur lors de la génération audio')
  } finally {
    isGenerating.value = false
    isLoading.value = false
  }
}

// Méthodes clonage
const handleCloneFile = (event) => {
  const file = event.target.files[0]
  if (file) {
    cloneForm.value.audioFile = file
  }
}

const uploadVoiceClone = async () => {
  if (!cloneForm.value.audioFile) return

  isCloning.value = true
  isLoading.value = true

  try {
    const result = await voiceGenService.uploadVoiceForCloning(
      cloneForm.value.audioFile,
      cloneForm.value.voiceName || 'MaVoix',
      cloneForm.value.speakerName || 'Speaker'
    )

    alert(`✅ Voix clonée avec succès! ID: ${result.voice_id}`)
    await loadClonedVoices()

    // Reset form
    cloneForm.value = { audioFile: null, voiceName: '', speakerName: '' }
    if (cloneFileInput.value) cloneFileInput.value.value = ''

  } catch (error) {
    console.error('Erreur clonage:', error)
    alert('Erreur lors du clonage vocal')
  } finally {
    isCloning.value = false
    isLoading.value = false
  }
}

const loadClonedVoices = async () => {
  try {
    const result = await voiceGenService.getClonedVoices()
    clonedVoices.value = result.voices || []
  } catch (error) {
    console.error('Erreur chargement voix clonées:', error)
  }
}

const testClonedVoice = async (voiceId) => {
  ttsForm.value.voiceType = 'cloned'
  ttsForm.value.clonedVoiceId = voiceId
  ttsForm.value.text = "Test de ma voix clonée. Cette technologie est incroyable!"
  await generateTTS()
}

// Méthodes STT
const handleSttFile = (event) => {
  const file = event.target.files[0]
  if (file) {
    sttForm.value.audioFile = file
    recordedAudio.value = null
  }
}

const startRecording = async () => {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    mediaRecorder = new MediaRecorder(stream)
    audioChunks = []

    mediaRecorder.ondataavailable = (event) => {
      audioChunks.push(event.data)
    }

    mediaRecorder.onstop = () => {
      const audioBlob = new Blob(audioChunks, { type: 'audio/wav' })
      recordedAudio.value = audioBlob
      sttForm.value.audioFile = null
      if (sttFileInput.value) sttFileInput.value.value = ''
    }

    mediaRecorder.start()
    isRecording.value = true
    recordingTime.value = 0

    recordingInterval = setInterval(() => {
      recordingTime.value++
    }, 1000)

  } catch (error) {
    console.error('Erreur enregistrement:', error)
    alert('Impossible d\'accéder au microphone')
  }
}

const stopRecording = () => {
  if (mediaRecorder && isRecording.value) {
    mediaRecorder.stop()
    mediaRecorder.stream.getTracks().forEach(track => track.stop())
    isRecording.value = false
    clearInterval(recordingInterval)
  }
}

const transcribe = async () => {
  isLoading.value = true

  try {
    let result
    if (recordedAudio.value) {
      result = await voiceGenService.transcribeRecording(recordedAudio.value)
    } else if (sttForm.value.audioFile) {
      result = await voiceGenService.transcribeAudio(sttForm.value.audioFile)
    } else {
      alert('Veuillez enregistrer ou uploader un fichier audio')
      return
    }

    resultText.value = result.transcript
    resultAudio.value = null

    // Ajouter à l'historique
    history.value.unshift({
      id: Date.now(),
      type: 'text',
      name: `Transcription: ${result.transcript.substring(0, 30)}...`,
      date: new Date().toLocaleString(),
      text: result.transcript
    })

  } catch (error) {
    console.error('Erreur transcription:', error)
    alert('Erreur lors de la transcription')
  } finally {
    isLoading.value = false
  }
}

// Méthodes nettoyage audio
const handleCleanFile = (event) => {
  const file = event.target.files[0]
  if (file) {
    cleanForm.value.audioFile = file
    cleanOriginalUrl.value = URL.createObjectURL(file)
  }
}

const cleanAudio = async () => {
  if (!cleanForm.value.audioFile) return

  isCleaning.value = true
  isLoading.value = true

  try {
    const cleanedBlob = await voiceGenService.cleanAudio(cleanForm.value.audioFile)

    resultAudio.value = cleanedBlob
    resultAudioUrl.value = URL.createObjectURL(cleanedBlob)
    resultText.value = ''

    alert('✅ Audio nettoyé avec succès!')

  } catch (error) {
    console.error('Erreur nettoyage:', error)
    alert('Erreur lors du nettoyage audio')
  } finally {
    isCleaning.value = false
    isLoading.value = false
  }
}

// Utilitaires
const downloadResult = () => {
  if (resultAudio.value) {
    const url = URL.createObjectURL(resultAudio.value)
    const a = document.createElement('a')
    a.href = url
    a.download = `voice-gen-${Date.now()}.wav`
    a.click()
    URL.revokeObjectURL(url)
  }
}

const copyResult = () => {
  if (resultText.value) {
    navigator.clipboard.writeText(resultText.value)
    alert('📋 Texte copié!')
  }
}

const saveToLibrary = () => {
  alert('💾 Audio sauvegardé dans votre bibliothèque!')
}

const shareAudio = () => {
  alert('📤 Lien de partage copié!')
}

const useTextForTTS = () => {
  if (resultText.value) {
    activeTab.value = 'tts'
    ttsForm.value.text = resultText.value
  }
}

const replayItem = (item) => {
  if (item.type === 'audio' && item.audio) {
    resultAudio.value = item.audio
    resultAudioUrl.value = URL.createObjectURL(item.audio)
  } else if (item.text) {
    resultText.value = item.text
  }
}

const clearHistory = () => {
  if (confirm('Effacer tout l\'historique?')) {
    history.value = []
  }
}

// Chargement initial
onMounted(async () => {
  const voicesData = await voiceGenService.getVoices()
  voices.value = voicesData.default_voices || []
  await loadClonedVoices()
})

onUnmounted(() => {
  if (recordingInterval) clearInterval(recordingInterval)
  if (mediaRecorder && mediaRecorder.stream) {
    mediaRecorder.stream.getTracks().forEach(track => track.stop())
  }
})
</script>
