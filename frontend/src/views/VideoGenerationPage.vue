<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <div>
        <h1 class="text-3xl font-bold">🎥 Génération de vidéos IA</h1>
        <p class="text-gray-600 mt-1">Créez des vidéos publicitaires en quelques minutes</p>
      </div>
      <div class="bg-purple-50 dark:bg-purple-900/20 px-4 py-2 rounded-lg">
        <span class="text-purple-600 font-semibold">🎬 345 crédits restants</span>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Formulaire -->
      <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
        <h2 class="text-xl font-semibold mb-4">Configurer votre vidéo</h2>

        <form @submit.prevent="generateVideo" class="space-y-4">
          <div>
            <label class="block text-sm font-medium mb-2">📝 Script / Description</label>
            <textarea
              v-model="form.script"
              rows="4"
              class="w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-purple-500"
              placeholder="Décrivez la vidéo que vous souhaitez créer..."
              required
            ></textarea>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium mb-2">🎨 Style vidéo</label>
              <select v-model="form.style" class="w-full px-4 py-2 border rounded-xl">
                <option value="advertisement">Publicitaire</option>
                <option value="explainer">Explicative</option>
                <option value="social">Réseaux sociaux</option>
                <option value="cinematic">Cinématique</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">⏱️ Durée</label>
              <select v-model="form.duration" class="w-full px-4 py-2 border rounded-xl">
                <option value="15">15 secondes (30 crédits)</option>
                <option value="30">30 secondes (50 crédits)</option>
                <option value="60">60 secondes (100 crédits)</option>
              </select>
            </div>
          </div>

          <div>
            <label class="block text-sm font-medium mb-2">🎵 Musique de fond</label>
            <select v-model="form.music" class="w-full px-4 py-2 border rounded-xl">
              <option value="corporate">Corporate/Professionnel</option>
              <option value="energetic">Énergique/Dynamique</option>
              <option value="calm">Calme/Ambiance</option>
              <option value="none">Sans musique</option>
            </select>
          </div>

          <div>
            <label class="block text-sm font-medium mb-2">🎤 Voix off</label>
            <select v-model="form.voiceover" class="w-full px-4 py-2 border rounded-xl">
              <option value="none">Sans voix off</option>
              <option value="male_fr">Homme - Français</option>
              <option value="female_fr">Femme - Français</option>
              <option value="male_en">Homme - Anglais</option>
              <option value="female_en">Femme - Anglais</option>
            </select>
          </div>

          <div class="bg-purple-50 dark:bg-purple-900/20 rounded-xl p-4">
            <div class="flex justify-between items-center">
              <span>Coût estimé :</span>
              <span class="text-2xl font-bold text-purple-600">{{ estimatedCost }} crédits</span>
            </div>
          </div>

          <button type="submit" :disabled="isGenerating" class="w-full py-3 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-xl font-semibold hover:shadow-lg transition-all disabled:opacity-50">
            <span v-if="isGenerating">🎬 Génération en cours...</span>
            <span v-else>🎥 Générer la vidéo</span>
          </button>
        </form>
      </div>

      <!-- Résultats -->
      <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
        <h2 class="text-xl font-semibold mb-4">📹 Vidéo générée</h2>

        <div v-if="generatedVideo" class="space-y-4">
          <video :src="generatedVideo.url" controls class="w-full rounded-xl shadow-lg"></video>
          <div class="flex space-x-3">
            <button @click="downloadVideo" class="flex-1 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700">📥 Télécharger</button>
            <button @click="shareVideo" class="flex-1 py-2 border border-purple-600 text-purple-600 rounded-lg hover:bg-purple-50">📤 Partager</button>
          </div>
          <div class="bg-green-50 p-3 rounded-lg">
            <p class="text-sm text-green-800">✅ Vidéo prête ! Durée: {{ form.duration }} secondes</p>
          </div>
        </div>

        <div v-else class="h-96 flex flex-col items-center justify-center text-center">
          <div class="w-32 h-32 bg-gray-100 rounded-2xl flex items-center justify-center mb-4">
            <span class="text-5xl">🎬</span>
          </div>
          <p class="text-gray-500">Configurez votre vidéo et cliquez sur "Générer"</p>
        </div>
      </div>
    </div>

    <!-- Templates -->
    <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm">
      <h2 class="text-xl font-semibold mb-4">📋 Templates populaires</h2>
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div v-for="template in templates" :key="template.name" @click="applyTemplate(template)" class="p-4 border rounded-xl hover:border-purple-500 cursor-pointer transition text-center">
          <span class="text-3xl mb-2 block">{{ template.icon }}</span>
          <p class="font-medium">{{ template.name }}</p>
          <p class="text-xs text-gray-500">{{ template.desc }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const form = ref({
  script: '',
  style: 'advertisement',
  duration: '30',
  music: 'corporate',
  voiceover: 'none'
})

const isGenerating = ref(false)
const generatedVideo = ref(null)

const estimatedCost = computed(() => {
  const costs = { 15: 30, 30: 50, 60: 100 }
  return costs[form.value.duration]
})

const templates = [
  { name: 'Promo Produit', icon: '🛍️', desc: 'Vidéo promotionnelle', script: 'Découvrez notre nouveau produit révolutionnaire qui va changer votre quotidien...' },
  { name: 'Tutoriel', icon: '📚', desc: 'Guide étape par étape', script: 'Dans ce tutoriel, nous allons vous montrer comment utiliser notre plateforme...' },
  { name: 'Témoignage', icon: '💬', desc: 'Client satisfait', script: 'Je suis ravi d\'utiliser cette plateforme, elle a transformé mon entreprise...' },
  { name: 'Annonce', icon: '📢', desc: 'Lancement', script: 'Annonce importante ! Notre nouvelle fonctionnalité est maintenant disponible...' }
]

const generateVideo = async () => {
  if (!form.value.script) return

  isGenerating.value = true
  await new Promise(resolve => setTimeout(resolve, 3000))

  generatedVideo.value = {
    url: 'https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_1mb.mp4'
  }

  isGenerating.value = false
}

const applyTemplate = (template) => {
  form.value.script = template.script
}

const downloadVideo = () => {
  alert('📥 Téléchargement de la vidéo...')
}

const shareVideo = () => {
  alert('📤 Lien de partage copié !')
}
</script>
