<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex justify-between items-center flex-wrap gap-4">
      <div>
        <h1 class="text-3xl font-bold text-white">🎯 Branding Kit IA</h1>
        <p class="text-gray-400 mt-1">Créez une identité de marque unique</p>
      </div>
      <div class="glass rounded-xl px-4 py-2">
        <span class="text-purple-400 font-semibold">🎨 {{ creditsStore.credits }} crédits</span>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Formulaire -->
      <div class="card p-6">
        <h2 class="text-xl font-semibold text-white mb-4">Informations de la marque</h2>

        <form @submit.prevent="generateBranding" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">🏢 Nom de l'entreprise</label>
            <input
              v-model="form.companyName"
              type="text"
              class="input"
              placeholder="Ex: Devosoft, TechCorp, etc."
              required
            >
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">🎯 Secteur</label>
            <select v-model="form.industry" class="input">
              <option value="tech">🚀 Technologie / SaaS</option>
              <option value="retail">🛍️ Commerce / Retail</option>
              <option value="service">💼 Services professionnels</option>
              <option value="health">💚 Santé / Bien-être</option>
              <option value="finance">💰 Finance / Banque</option>
              <option value="education">📚 Éducation / Formation</option>
              <option value="food">🍽️ Restauration / Agroalimentaire</option>
              <option value="fashion">👗 Mode / Luxe</option>
            </select>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">🎨 Valeurs de la marque</label>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="value in valuesList"
                :key="value"
                type="button"
                @click="toggleValue(value)"
                :class="selectedValues.includes(value) ? 'value-badge-active' : 'value-badge'"
                class="px-3 py-1.5 rounded-full text-sm transition-all duration-200"
              >
                {{ value }}
              </button>
            </div>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">📝 Description</label>
            <textarea
              v-model="form.description"
              rows="3"
              class="input resize-none"
              placeholder="Décrivez votre marque, ses objectifs, son public cible..."
            ></textarea>
            <p class="text-xs text-gray-500 mt-1">{{ form.description.length }} / 500 caractères</p>
          </div>

          <div class="credit-card rounded-xl p-4">
            <div class="flex justify-between items-center">
              <span class="text-gray-300">Coût :</span>
              <span class="text-2xl font-bold text-purple-400">15 crédits</span>
            </div>
            <p class="text-xs text-gray-500 mt-1">Génération complète d'une identité de marque</p>
          </div>

          <div v-if="errorMessage" class="error-message">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <circle cx="10" cy="10" r="9" stroke="currentColor" stroke-width="1.5"/>
              <path d="M10 6V10M10 14H10.008" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
            {{ errorMessage }}
          </div>

          <button
            type="submit"
            :disabled="isGenerating || creditsStore.credits < 15 || !form.companyName"
            class="btn-primary w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
          >
            <span v-if="isGenerating" class="inline-flex items-center justify-center gap-2">
              <span class="spinner !w-5 !h-5"></span>
              Génération en cours...
            </span>
            <span v-else>🎯 Générer mon branding</span>
          </button>
        </form>
      </div>

      <!-- Résultats -->
      <div class="space-y-6">
        <!-- Loading State -->
        <div v-if="isGenerating" class="card p-12 flex flex-col items-center justify-center min-h-[500px]">
          <div class="w-20 h-20 border-4 border-purple-500 border-t-transparent rounded-full animate-spin mb-6"></div>
          <p class="text-gray-400 font-medium">Génération du kit branding...</p>
          <p class="text-sm text-gray-500 mt-2">Création de votre identité visuelle</p>
          <div class="mt-4 flex gap-1">
            <div class="w-2 h-2 bg-purple-500 rounded-full animate-bounce" style="animation-delay: 0s"></div>
            <div class="w-2 h-2 bg-purple-500 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
            <div class="w-2 h-2 bg-purple-500 rounded-full animate-bounce" style="animation-delay: 0.4s"></div>
          </div>
        </div>

        <!-- Result State -->
        <div v-else-if="brandingResult" class="card p-6">
          <div class="flex justify-between items-center mb-6 pb-4 border-b border-white/10">
            <h2 class="text-xl font-semibold text-white">✨ Identité visuelle</h2>
            <button @click="saveBranding" class="icon-btn" title="Sauvegarder">
              💾
            </button>
          </div>

          <!-- Couleurs -->
          <div class="mb-6">
            <h3 class="font-medium text-gray-300 mb-3 flex items-center gap-2">
              <span class="text-xl">🎨</span> Palette de couleurs
            </h3>
            <div class="flex flex-wrap gap-3">
              <div v-for="color in brandingResult.colors" :key="color" class="text-center group">
                <div
                  class="w-20 h-20 rounded-xl shadow-lg transition-transform group-hover:scale-105 cursor-pointer"
                  :style="{ backgroundColor: color }"
                  @click="copyToClipboard(color)"
                ></div>
                <p class="text-xs text-gray-400 mt-2 font-mono">{{ color }}</p>
              </div>
            </div>
          </div>

          <!-- Polices -->
          <div class="mb-6">
            <h3 class="font-medium text-gray-300 mb-3 flex items-center gap-2">
              <span class="text-xl">✍️</span> Polices suggérées
            </h3>
            <div class="space-y-3">
              <div v-for="font in brandingResult.fonts" :key="font.name" class="font-card p-3 rounded-xl">
                <p :style="{ fontFamily: font.name }" class="text-lg text-white">
                  {{ font.name }} - {{ font.description }}
                </p>
                <p class="text-xs text-gray-500 mt-1">Paragraphe d'exemple avec cette police</p>
              </div>
            </div>
          </div>

          <!-- Logos -->
          <div class="mb-6">
            <h3 class="font-medium text-gray-300 mb-3 flex items-center gap-2">
              <span class="text-xl">🖼️</span> Suggestions de logo
            </h3>
            <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div
                v-for="(logo, index) in brandingResult.logos"
                :key="index"
                class="logo-card aspect-square rounded-xl flex flex-col items-center justify-center gap-2 cursor-pointer transition-all"
                @click="copyToClipboard(logo)"
              >
                <span class="text-4xl">{{ logo }}</span>
                <span class="text-xs text-gray-400">Cliquer pour copier</span>
              </div>
            </div>
          </div>

          <!-- Slogans -->
          <div>
            <h3 class="font-medium text-gray-300 mb-3 flex items-center gap-2">
              <span class="text-xl">💬</span> Slogans générés
            </h3>
            <div class="space-y-2">
              <div
                v-for="slogan in brandingResult.slogans"
                :key="slogan"
                class="slogan-card p-3 rounded-xl cursor-pointer transition-all group"
                @click="copyToClipboard(slogan)"
              >
                <p class="italic text-gray-200 group-hover:text-white transition">"{{ slogan }}"</p>
                <div class="opacity-0 group-hover:opacity-100 transition text-right">
                  <span class="text-xs text-purple-400">📋 Copier</span>
                </div>
              </div>
            </div>
          </div>

          <div class="mt-6 pt-4 border-t border-white/10 text-center">
            <p class="text-xs text-gray-500">✨ Cliquez sur n'importe quel élément pour le copier</p>
          </div>
        </div>

        <!-- Empty State -->
        <div v-else class="card p-12 flex flex-col items-center justify-center text-center min-h-[500px]">
          <div class="w-24 h-24 glass rounded-2xl flex items-center justify-center mb-4">
            <span class="text-5xl">🎨</span>
          </div>
          <p class="text-gray-400">Votre branding kit apparaîtra ici</p>
          <p class="text-xs text-gray-500 mt-2">Remplissez le formulaire pour générer votre identité</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useCreditsStore } from '../stores/credits'
import { useNotificationStore } from '../stores/notification'
import designSystemService from '../services/designSystemService'

const creditsStore = useCreditsStore()
const notificationStore = useNotificationStore()

const isGenerating = ref(false)
const brandingResult = ref(null)
const errorMessage = ref('')

const form = ref({
  companyName: '',
  industry: 'tech',
  description: ''
})

const valuesList = ['Moderne', 'Innovant', 'Fiable', 'Accessible', 'Premium', 'Écologique', 'Dynamique', 'Élégant', 'Minimaliste', 'Ludique', 'Professionnel', 'Chaleureux']
const selectedValues = ref(['Moderne', 'Innovant'])

const generateBranding = async () => {
  if (!form.value.companyName.trim()) {
    errorMessage.value = 'Veuillez entrer le nom de votre entreprise'
    notificationStore.notifyWarning(errorMessage.value)
    return
  }

  if (creditsStore.credits < 15) {
    errorMessage.value = 'Crédits insuffisants. Besoin de 15 crédits.'
    notificationStore.notifyLowCredits(creditsStore.credits)
    return
  }

  isGenerating.value = true
  errorMessage.value = ''
  notificationStore.notifyInfo('Génération de votre identité de marque en cours...')

  try {
    const result = await designSystemService.generate({
      companyName: form.value.companyName,
      industry: form.value.industry,
      description: form.value.description,
      values: selectedValues.value
    })

    brandingResult.value = result.data
    await creditsStore.fetchCredits()

    notificationStore.notifySuccess('Kit branding généré avec succès !')
  } catch (error) {
    console.error('Erreur génération:', error)
    errorMessage.value = error.response?.data?.message || 'Erreur lors de la génération'
    notificationStore.notifyError(errorMessage.value)
  } finally {
    isGenerating.value = false
  }
}

const saveBranding = async () => {
  if (brandingResult.value) {
    try {
      await designSystemService.save(brandingResult.value)
      notificationStore.notifySuccess('✅ Kit branding sauvegardé avec succès')
    } catch (error) {
      console.error('Erreur sauvegarde:', error)
      notificationStore.notifyError('Erreur lors de la sauvegarde')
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

const copyToClipboard = (text) => {
  navigator.clipboard.writeText(text)
  notificationStore.notifySuccess(`"${text}" copié dans le presse-papier`)
}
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

.card:hover {
  border-color: rgba(139, 92, 246, 0.3);
}

/* Credit Card */
.credit-card {
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.1), rgba(59, 130, 246, 0.1));
  border: 1px solid rgba(255, 255, 255, 0.05);
}

/* Value Badges */
.value-badge {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #a1a1aa;
}

.value-badge:hover {
  background: rgba(139, 92, 246, 0.2);
  border-color: rgba(139, 92, 246, 0.3);
  color: white;
}

.value-badge-active {
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.3), rgba(59, 130, 246, 0.3));
  border: 1px solid rgba(139, 92, 246, 0.5);
  color: white;
}

/* Font Card */
.font-card {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.3s ease;
}

.font-card:hover {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(139, 92, 246, 0.3);
}

/* Logo Card */
.logo-card {
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.1), rgba(59, 130, 246, 0.1));
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.3s ease;
}

.logo-card:hover {
  transform: translateY(-4px);
  border-color: rgba(139, 92, 246, 0.5);
  box-shadow: 0 10px 20px -5px rgba(139, 92, 246, 0.2);
}

/* Slogan Card */
.slogan-card {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.3s ease;
}

.slogan-card:hover {
  background: rgba(139, 92, 246, 0.1);
  border-color: rgba(139, 92, 246, 0.3);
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
  font-size: 18px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.icon-btn:hover {
  background: rgba(139, 92, 246, 0.2);
  color: white;
  border-color: rgba(139, 92, 246, 0.3);
}

/* Glass effect */
.glass {
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.05);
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

/* Bounce animation for loading dots */
@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-6px);
  }
}

.animate-bounce {
  animation: bounce 0.6s infinite;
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
  box-shadow: 0 10px 25px -5px rgba(139, 92, 246, 0.4);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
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
  border-color: #8b5cf6;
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

/* Textarea styling */
textarea.input {
  resize: vertical;
}

/* Responsive */
@media (max-width: 640px) {
  .logo-card {
    font-size: 24px;
  }

  .value-badge, .value-badge-active {
    font-size: 12px;
    padding: 4px 10px;
  }
}
</style>
