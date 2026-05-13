import api from './api'

export default {
  // === TEXT GENERATION ===
  async generateText(params) {
    const response = await api.post('/ai/generate/text', {
      topic: params.topic,
      type: params.type,
      tone: params.tone,
      length: params.length,
      language: params.language
    })
    return response.data
  },

  async getTextHistory(page = 1) {
    const response = await api.get('/ai/text/history', { params: { page } })
    return response.data
  },

  // === IMAGE GENERATION ===
  async generateImage(params) {
    const response = await api.post('/ai/generate/image', {
      prompt: params.prompt,
      style: params.style,
      quality: params.quality,
      size: params.size,
      count: params.count || 1
    })
    return response.data
  },

  async getImageHistory(page = 1) {
    const response = await api.get('/ai/image/history', { params: { page } })
    return response.data
  },

  async deleteImage(id) {
    const response = await api.delete(`/ai/image/${id}`)
    return response.data
  },

  // === VIDEO GENERATION ===
  async generateVideo(params) {
    const response = await api.post('/ai/generate/video', {
      script: params.script,
      style: params.style,
      duration: params.duration,
      music: params.music,
      voiceover: params.voiceover
    })
    return response.data
  },

  async getVideoHistory(page = 1) {
    const response = await api.get('/ai/video/history', { params: { page } })
    return response.data
  },

  // === VOICE GENERATION ===
  async generateVoice(params) {
    const response = await api.post('/voice/generate', {
      text: params.text,
      voice: params.voice,
      voice_type: params.voiceType || 'default',
      custom_voice_id: params.customVoiceId || null
    })
    return response.data
  },

  async getVoices() {
    const response = await api.get('/voice/voices')
    return response.data
  },

  // CORRECTION ICI : /voice/clone au lieu de /ai/voice/clone
  async cloneVoice(audioFile, voiceName) {
    const formData = new FormData()
    formData.append('audio', audioFile)
    formData.append('name', voiceName)
    const response = await api.post('/voice/clone', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  },

  async getClonedVoices() {
    const response = await api.get('/voice/cloned')
    return response.data
  },

  async transcribeAudio(audioFile) {
    const formData = new FormData()
    formData.append('audio', audioFile)
    const response = await api.post('/voice/transcribe', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  },

  async cleanAudio(audioFile) {
    const formData = new FormData()
    formData.append('audio', audioFile)
    const response = await api.post('/voice/clean', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  },

  async getVoiceHistory() {
    const response = await api.get('/voice/history')
    return response.data
  },

  async getGenerationStatus(id) {
    const response = await api.get(`/ai/generations/${id}/status`)
    return response.data
  }
}
