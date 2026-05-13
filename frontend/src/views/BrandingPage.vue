<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <div>
        <h1 class="text-3xl font-bold">🎯 Branding Kit IA</h1>
        <p class="text-gray-600 mt-1">Créez une identité de marque unique</p>
      </div>
      <div class="bg-purple-50 dark:bg-purple-900/20 px-4 py-2 rounded-lg">
        <span class="text-purple-600 font-semibold">🎨 {{ creditsStore.credits }} crédits</span>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Formulaire -->
      <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
        <h2 class="text-xl font-semibold mb-4">Informations de la marque</h2>

        <form @submit.prevent="generateBranding" class="space-y-4">
          <div>
            <label class="block text-sm font-medium mb-2">🏢 Nom de l'entreprise</label>
            <input v-model="form.companyName" type="text" class="w-full px-4 py-3 border rounded-xl" required>
          </div>

          <div>
            <label class="block text-sm font-medium mb-2">🎯 Secteur</label>
            <select v-model="form.industry" class="w-full px-4 py-2 border rounded-xl">
              <option value="tech">Technologie / SaaS</option>
              <option value="retail">Commerce / Retail</option>
              <option value="service">Services professionnels</option>
              <option value="health">Santé / Bien-être</option>
            </select>
          </div>

          <div>
            <label class="block text-sm font-medium mb-2">🎨 Valeurs</label>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="value in valuesList"
                :key="value"
                type="button"
                @click="toggleValue(value)"
                :class="selectedValues.includes(value) ? 'bg-primary-600 text-white' : 'bg-gray-100'"
                class="px-3 py-1 rounded-full text-sm transition"
              >
                {{ value }}
              </button>
            </div>
          </div>

          <div>
            <label class="block text-sm font-medium mb-2">📝 Description</label>
            <textarea v-model="form.description" rows="3" class="w-full px-4 py-3 border rounded-xl"></textarea>
          </div>

          <div class="bg-gray-50 dark:bg-dark-100 rounded-xl p-4">
            <div class="flex justify-between items-center">
              <span>Coût :</span>
              <span class="text-2xl font-bold text-purple-600">15 crédits</span>
            </div>
          </div>

          <button
            type="submit"
            :disabled="isGenerating || creditsStore.credits < 15"
            class="w-full py-3 gradient-bg text-white rounded-xl font-semibold disabled:opacity-50"
          >
            {{ isGenerating ? '🎨 Génération...' : '🎯 Générer mon branding' }}
          </button>
        </form>
      </div>

      <!-- Résultats -->
      <div class="space-y-6">
        <div v-if="isGenerating" class="bg-white dark:bg-dark-200 rounded-2xl p-6 h-96 flex flex-col items-center justify-center">
          <div class="w-16 h-16 border-4 border-purple-600 border-t-transparent rounded-full animate-spin mb-4"></div>
          <p class="text-gray-500">Génération du kit branding...</p>
        </div>

        <div v-else-if="brandingResult" class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
          <div class="flex justify-between items-center mb-4">
            <h2 class="text-xl font-semibold">✨ Identité visuelle</h2>
            <button @click="saveBranding" class="text-purple-600">💾 Sauvegarder</button>
          </div>

          <!-- Couleurs -->
          <div class="mb-6">
            <h3 class="font-medium mb-3">🎨 Palette de couleurs</h3>
            <div class="flex space-x-3">
              <div v-for="color in brandingResult.colors" :key="color" class="text-center">
                <div class="w-16 h-16 rounded-xl shadow-md" :style="{ backgroundColor: color }"></div>
                <p class="text-xs mt-1">{{ color }}</p>
              </div>
            </div>
          </div>

          <!-- Polices -->
          <div class="mb-6">
            <h3 class="font-medium mb-3">✍️ Polices suggérées</h3>
            <div class="space-y-2">
              <div v-for="font in brandingResult.fonts" :key="font.name" class="p-3 bg-gray-50 rounded-lg">
                <p :style="{ fontFamily: font.name }" class="text-lg">{{ font.name }} - {{ font.description }}</p>
              </div>
            </div>
          </div>

          <!-- Logos -->
          <div class="mb-6">
            <h3 class="font-medium mb-3">🖼️ Suggestions de logo</h3>
            <div class="grid grid-cols-3 gap-3">
              <div v-for="logo in brandingResult.logos" :key="logo" class="aspect-square bg-gradient-to-br from-primary-100 to-secondary-100 rounded-xl flex items-center justify-center text-3xl">
                {{ logo }}
              </div>
            </div>
          </div>

          <!-- Slogans -->
          <div>
            <h3 class="font-medium mb-3">💬 Slogans générés</h3>
            <div class="space-y-2">
              <p v-for="slogan in brandingResult.slogans" :key="slogan" class="p-3 bg-gray-50 rounded-lg italic">"{{ slogan }}"</p>
            </div>
          </div>
        </div>

        <div v-else class="bg-white dark:bg-dark-200 rounded-2xl p-6 h-96 flex flex-col items-center justify-center text-center">
          <span class="text-6xl mb-4">🎨</span>
          <p class="text-gray-500">Votre branding kit apparaîtra ici</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useCreditsStore } from '../stores/credits'
import designSystemService from '../services/designSystemService'

const creditsStore = useCreditsStore()

const isGenerating = ref(false)
const brandingResult = ref(null)

const form = ref({
  companyName: '',
  industry: 'tech',
  description: ''
})

const valuesList = ['Moderne', 'Innovant', 'Fiable', 'Accessible', 'Premium', 'Écologique', 'Dynamique', 'Élégant']
const selectedValues = ref(['Moderne', 'Innovant'])

const generateBranding = async () => {
  if (creditsStore.credits < 15) {
    alert('Crédits insuffisants')
    return
  }

  isGenerating.value = true
  try {
    const result = await designSystemService.generate({
      companyName: form.value.companyName,
      industry: form.value.industry,
      description: form.value.description,
      values: selectedValues.value
    })
    brandingResult.value = result.data
    await creditsStore.fetchCredits()
  } catch (error) {
    console.error('Erreur génération:', error)
    alert(error.response?.data?.message || 'Erreur lors de la génération')
  } finally {
    isGenerating.value = false
  }
}

const saveBranding = async () => {
  if (brandingResult.value) {
    try {
      await designSystemService.save(brandingResult.value)
      alert('✅ Kit branding sauvegardé')
    } catch (error) {
      console.error('Erreur sauvegarde:', error)
    }
  }
}

const toggleValue = (value) => {
  if (selectedValues.value.includes(value)) {
    selectedValues.value = selectedValues.value.filter(v => v !== value)
  } else {
    selectedValues.value.push(value)
  }
}
</script>
