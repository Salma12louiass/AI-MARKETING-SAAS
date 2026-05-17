import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../services/api'

export const useNotificationStore = defineStore('notification', () => {
  const notifications = ref([])
  const unreadCount = ref(0)
  const isLoading = ref(false)

  // Récupérer les notifications depuis le backend
  const fetchNotifications = async () => {
    isLoading.value = true
    try {
      const response = await api.get('/notifications')
      notifications.value = response.data || []
      unreadCount.value = notifications.value.filter(n => !n.read).length
      return notifications.value
    } catch (error) {
      console.error('Erreur chargement notifications:', error)
      return []
    } finally {
      isLoading.value = false
    }
  }

  // Ajouter une notification
  const addNotification = (notification) => {
    notifications.value.unshift({
      id: Date.now(),
      ...notification,
      created_at: new Date().toISOString(),
      read: false
    })
    unreadCount.value++

    // Sauvegarder dans le backend
    try {
      api.post('/notifications', notification)
    } catch (error) {
      console.error('Erreur sauvegarde notification:', error)
    }
  }

  // Marquer comme lu
  const markAsRead = async (id) => {
    const notif = notifications.value.find(n => n.id === id)
    if (notif && !notif.read) {
      notif.read = true
      unreadCount.value--
      try {
        await api.put(`/notifications/${id}/read`)
      } catch (error) {
        console.error('Erreur marquage lu:', error)
      }
    }
  }

  // Marquer toutes comme lues
  const markAllAsRead = async () => {
    notifications.value.forEach(n => n.read = true)
    unreadCount.value = 0
    try {
      await api.post('/notifications/mark-all-read')
    } catch (error) {
      console.error('Erreur marquage tout lu:', error)
    }
  }

  // Supprimer une notification
  const deleteNotification = async (id) => {
    const index = notifications.value.findIndex(n => n.id === id)
    if (index !== -1) {
      if (!notifications.value[index].read) {
        unreadCount.value--
      }
      notifications.value.splice(index, 1)
      try {
        await api.delete(`/notifications/${id}`)
      } catch (error) {
        console.error('Erreur suppression notification:', error)
      }
    }
  }

  // Notification de génération en cours
  const notifyGenerationStarted = (type, id) => {
    addNotification({
      type: 'info',
      title: `${getTypeIcon(type)} Génération ${getTypeName(type)} en cours`,
      message: `Votre ${getTypeName(type)} est en cours de génération...`,
      generation_id: id,
      generation_type: type,
      status: 'processing'
    })
  }

  // Notification de génération terminée
  const notifyGenerationCompleted = (type, id, result) => {
    addNotification({
      type: 'success',
      title: `${getTypeIcon(type)} ${getTypeName(type)} généré avec succès !`,
      message: `Votre ${getTypeName(type)} est prêt à être consulté.`,
      generation_id: id,
      generation_type: type,
      status: 'completed',
      result_url: result.url
    })
  }

  // Notification de génération échouée
  const notifyGenerationFailed = (type, id, error) => {
    addNotification({
      type: 'error',
      title: `${getTypeIcon(type)} Échec de la génération ${getTypeName(type)}`,
      message: `Une erreur est survenue: ${error}`,
      generation_id: id,
      generation_type: type,
      status: 'failed'
    })
  }

  // Notification de crédits faibles
  const notifyLowCredits = (credits) => {
    if (credits < 100 && credits > 0) {
      addNotification({
        type: 'warning',
        title: '⚠️ Crédits faibles',
        message: `Il vous reste ${credits} crédits. Pensez à recharger bientôt !`,
        action: 'recharge'
      })
    } else if (credits <= 0) {
      addNotification({
        type: 'error',
        title: '❌ Plus de crédits !',
        message: 'Vous avez épuisé tous vos crédits. Rechargez pour continuer.',
        action: 'recharge'
      })
    }
  }

  // Helper
  const getTypeIcon = (type) => {
    const icons = {
      voice: '🎤',
      image: '🎨',
      video: '🎥',
      text: '📝',
      clone: '🎭',
      clean: '🧹'
    }
    return icons[type] || '📊'
  }

  const getTypeName = (type) => {
    const names = {
      voice: 'voix',
      image: 'image',
      video: 'vidéo',
      text: 'texte',
      clone: 'clonage vocal',
      clean: 'nettoyage audio'
    }
    return names[type] || type
  }

  return {
    notifications,
    unreadCount,
    isLoading,
    fetchNotifications,
    addNotification,
    markAsRead,
    markAllAsRead,
    deleteNotification,
    notifyGenerationStarted,
    notifyGenerationCompleted,
    notifyGenerationFailed,
    notifyLowCredits
  }
})
