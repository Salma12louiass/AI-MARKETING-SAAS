// frontend/src/services/aiService.js (version complète)

import api from './api'

export default {
  // ==================== TEXT GENERATION ====================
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

  async deleteText(id) {
    const response = await api.delete(`/ai/text/${id}`)
    return response.data
  },

  // ==================== IMAGE GENERATION ====================
async generateImage(params) {
    // Normalisation des paramètres
    const payload = {
      prompt: params.prompt,
      style: params.style || 'realistic',
      quality: params.quality || 'standard',
      size: this.getSizeFromParams(params.size, params.aspectRatio),
      count: params.count || 1,
      language: params.language || 'auto'
    }

    const response = await api.post('/ai/generate/image', payload)
    return response.data
  },

  async getImageHistory(page = 1, perPage = 15) {
    const response = await api.get('/ai/image/history', {
      params: { page, per_page: perPage }
    })
    return response.data
  },

  async deleteImage(id) {
    const response = await api.delete(`/ai/image/${id}`)
    return response.data
  },

  // ==================== VIDEO GENERATION ====================
  async getVideoModels() {
    const response = await api.get('/video/models')
    return response.data
  },

  async generateVideo(params) {
    const response = await api.post('/video/generate', {
      prompt: params.prompt,
      model: params.model || 'marketing',
      duration: params.duration || 15,
      fps: params.fps || 24,
      aspect_ratio: params.aspectRatio || '9:16',
      style: params.style || 'realistic',
      negative_prompt: params.negativePrompt || null
    })
    return response.data
  },

  async getVideoHistory(page = 1) {
    const response = await api.get('/video/history', { params: { page } })
    return response.data
  },

  async getVideoStatus(id) {
    const response = await api.get(`/video/status/${id}`)
    return response.data
  },

  async deleteVideo(id) {
    const response = await api.delete(`/video/${id}`)
    return response.data
  },

  // ==================== VOICE GENERATION ====================
  async getVoices() {
    const response = await api.get('/voice/voices')
    return response.data
  },

  async generateVoice(params) {
    const response = await api.post('/voice/generate', {
      text: params.text,
      voice: params.voice,
      voice_type: params.voiceType || 'default',
      custom_voice_id: params.customVoiceId || null
    })
    return response.data
  },

  async cloneVoice(audioFile, name) {
    const formData = new FormData()
    formData.append('audio', audioFile)
    formData.append('name', name)
    const response = await api.post('/voice/clone', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  },

  async getClonedVoices() {
    const response = await api.get('/voice/cloned')
    return response.data
  },

  async deleteClonedVoice(id) {
    const response = await api.delete(`/voice/cloned/${id}`)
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

  async deleteVoiceGeneration(id) {
    const response = await api.delete(`/voice/history/${id}`)
    return response.data
  },

  // ==================== GENERATION STATUS ====================
  async getGenerationStatus(id) {
    const response = await api.get(`/ai/generations/${id}/status`)
    return response.data
  },

  // ==================== Helper Methods ====================
  getSizeFromDimensions(size, aspectRatio) {
    // Mapping des tailles
    const sizeMap = {
      '1024x1024': '1024x1024',
      '1024x768': '1024x768',
      '768x1024': '768x1024',
      'square': '1024x1024',
      'landscape': '1024x768',
      'portrait': '768x1024'
    }

    if (sizeMap[size]) return sizeMap[size]
    if (aspectRatio === '16:9') return '1024x576'
    if (aspectRatio === '9:16') return '576x1024'
    if (aspectRatio === '4:3') return '1024x768'
    if (aspectRatio === '1:1') return '1024x1024'

    return '768x768'
  }
}
