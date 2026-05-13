<template>
  <div class="p-8">
    <h1 class="text-2xl font-bold mb-4">Test API Backend</h1>

    <div class="space-y-4">
      <div class="bg-gray-100 p-4 rounded">
        <h2 class="font-semibold">Statut API</h2>
        <pre>{{ apiStatus }}</pre>
      </div>

      <div class="bg-gray-100 p-4 rounded">
        <h2 class="font-semibold">Crédits</h2>
        <pre>{{ credits }}</pre>
      </div>

      <button @click="testApi" class="px-4 py-2 bg-primary-600 text-white rounded">
        Tester l'API
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '../services/api'
import { useCreditsStore } from '../stores/credits'

const creditsStore = useCreditsStore()
const apiStatus = ref('En attente...')
const credits = ref(null)

const testApi = async () => {
  try {
    const response = await api.get('/health')
    apiStatus.value = JSON.stringify(response.data, null, 2)
  } catch (error) {
    apiStatus.value = `Erreur: ${error.message}`
  }

  await creditsStore.fetchCredits()
  credits.value = creditsStore.credits
}
</script>
