import api from './api'

class GenerationStatusService {
  constructor() {
    this.pollingIntervals = new Map()
    this.notificationStore = null
  }

  setNotificationStore(store) {
    this.notificationStore = store
  }

  // Démarrer le polling pour une génération
  startPolling(generationId, type) {
    if (this.pollingIntervals.has(generationId)) {
      return
    }

    const interval = setInterval(async () => {
      try {
        const response = await api.get(`/ai/generations/${generationId}/status`)
        const status = response.data

        if (status.status === 'completed') {
          this.stopPolling(generationId)
          if (this.notificationStore) {
            this.notificationStore.notifyGenerationCompleted(type, generationId, status)
          }
          // Émettre un événement pour le toast
          window.dispatchEvent(new CustomEvent('generation-completed', {
            detail: { type, id: generationId, result: status }
          }))
        } else if (status.status === 'failed') {
          this.stopPolling(generationId)
          if (this.notificationStore) {
            this.notificationStore.notifyGenerationFailed(type, generationId, status.error)
          }
        }
      } catch (error) {
        console.error('Erreur vérification statut:', error)
      }
    }, 3000) // Vérifier toutes les 3 secondes

    this.pollingIntervals.set(generationId, interval)
  }

  // Arrêter le polling
  stopPolling(generationId) {
    const interval = this.pollingIntervals.get(generationId)
    if (interval) {
      clearInterval(interval)
      this.pollingIntervals.delete(generationId)
    }
  }

  // Arrêter tous les polling
  stopAllPolling() {
    this.pollingIntervals.forEach((interval) => {
      clearInterval(interval)
    })
    this.pollingIntervals.clear()
  }
}

export default new GenerationStatusService()
