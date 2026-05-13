import api from './api'

const VOICE_GEN_URL = 'http://localhost:8003/api/v1'

export default {
  // Récupérer toutes les voix disponibles
  async getVoices() {
    try {
      const response = await fetch(`${VOICE_GEN_URL}/voices`)
      return await response.json()
    } catch (error) {
      console.error('Erreur chargement voix:', error)
      // Voix par défaut en cas d'erreur
      return {
        default_voices: [
          { name: 'fr-FR-DeniseNeural', gender: 'Femme', language: 'Français' },
          { name: 'fr-FR-HenriNeural', gender: 'Homme', language: 'Français' },
          { name: 'en-US-JennyNeural', gender: 'Femme', language: 'Anglais' },
          { name: 'en-US-GuyNeural', gender: 'Homme', language: 'Anglais' },
          { name: 'ar-EG-SalmaNeural', gender: 'Femme', language: 'Arabe' }
        ]
      }
    }
  },

  // Génération TTS classique
  async generateTTS(text, voice, voiceType = 'default', customVoiceId = null) {
    const formData = new FormData()
    formData.append('text', text)
    formData.append('voice', voice)
    formData.append('voice_type', voiceType)
    if (customVoiceId) formData.append('custom_voice_id', customVoiceId)

    const response = await fetch(`${VOICE_GEN_URL}/generate`, {
      method: 'POST',
      body: formData
    })
    return await response.blob()
  },

  // Upload d'une voix pour clonage
  async uploadVoiceForCloning(audioFile, voiceName, speakerName) {
    const formData = new FormData()
    formData.append('audio_file', audioFile)
    formData.append('voice_name', voiceName)
    formData.append('speaker_name', speakerName)

    const response = await fetch(`${VOICE_GEN_URL}/clone/upload`, {
      method: 'POST',
      body: formData
    })
    return await response.json()
  },

  // Récupérer la liste des voix clonées
  async getClonedVoices() {
    const response = await fetch(`${VOICE_GEN_URL}/clone/list`)
    return await response.json()
  },

  // Générer avec voix clonée
  async generateWithClonedVoice(text, voiceId) {
    const response = await fetch(`${VOICE_GEN_URL}/clone/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ text, voice_id: voiceId })
    })
    return await response.blob()
  },

  // Transcription audio vers texte (STT)
  async transcribeAudio(audioFile) {
    const formData = new FormData()
    formData.append('file', audioFile)

    const response = await fetch(`${VOICE_GEN_URL}/transcribe`, {
      method: 'POST',
      body: formData
    })
    return await response.json()
  },

  // Transcription d'un enregistrement vocal
  async transcribeRecording(audioBlob) {
    const formData = new FormData()
    formData.append('audio', audioBlob, 'recording.wav')

    const response = await fetch(`${VOICE_GEN_URL}/transcribe-record`, {
      method: 'POST',
      body: formData
    })
    return await response.json()
  },

  // Nettoyage audio (réduction bruit)
  async cleanAudio(audioFile) {
    const formData = new FormData()
    formData.append('file', audioFile)

    const response = await fetch(`${VOICE_GEN_URL}/clean`, {
      method: 'POST',
      body: formData
    })
    return await response.blob()
  }
}
