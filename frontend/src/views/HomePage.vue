<template>
  <div class="min-h-screen">
    <!-- Navbar -->
    <nav class="fixed top-0 w-full bg-white/90 backdrop-blur-md z-50 border-b border-gray-200">
      <div class="container mx-auto px-6 py-4">
        <div class="flex justify-between items-center">
          <div class="flex items-center space-x-2">
            <div class="w-10 h-10 gradient-bg rounded-lg"></div>
            <span class="text-2xl font-bold text-gradient">Devosoft Brandkit</span>
          </div>
          <div class="hidden md:flex space-x-8">
            <a href="#features" class="text-gray-700 hover:text-primary-600 transition">Fonctionnalités</a>
            <a href="#pricing" class="text-gray-700 hover:text-primary-600 transition">Tarifs</a>
            <a href="#about" class="text-gray-700 hover:text-primary-600 transition">À propos</a>
          </div>
          <div class="flex space-x-4">
            <router-link to="/login" class="px-6 py-2 text-primary-600 border border-primary-600 rounded-lg hover:bg-primary-50 transition">
              Connexion
            </router-link>
            <router-link to="/register" class="px-6 py-2 gradient-bg text-white rounded-lg hover:shadow-lg transition">
              Commencer
            </router-link>
          </div>
        </div>
      </div>
    </nav>

    <!-- Hero Section -->
    <section class="pt-32 pb-20 px-6">
      <div class="container mx-auto">
        <div class="text-center max-w-4xl mx-auto">
          <div class="inline-block px-4 py-2 bg-primary-50 rounded-full mb-6">
            <span class="text-primary-600 font-semibold">🚀 IA Générative Avancée</span>
          </div>
          <h1 class="text-5xl md:text-7xl font-bold mb-6">
            <span class="text-gradient">Révolutionnez</span>
            <br />
            Votre Marketing avec l'IA
          </h1>
          <p class="text-xl text-gray-600 mb-10">
            Créez des publicités, vidéos, images et contenus marketing en quelques secondes.
            La suite complète pilotée par l'intelligence artificielle.
          </p>
          <div class="flex flex-col sm:flex-row gap-4 justify-center">
            <router-link to="/register" class="px-8 py-4 gradient-bg text-white rounded-xl font-semibold hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-1">
              Commencer Gratuitement
            </router-link>
            <button class="px-8 py-4 border-2 border-gray-300 rounded-xl font-semibold hover:border-primary-600 hover:text-primary-600 transition">
              Voir la Démo
            </button>
          </div>
          <div class="mt-12 flex justify-center space-x-8 text-sm text-gray-500">
            <span>✅ Aucune carte de crédit requise</span>
            <span>✅ Essai gratuit 14 jours</span>
            <span>✅ Annulation à tout moment</span>
          </div>
        </div>
      </div>
    </section>

    <!-- Features Section -->
    <section id="features" class="py-20 bg-gray-50">
      <div class="container mx-auto px-6">
        <div class="text-center mb-16">
          <h2 class="text-4xl font-bold mb-4">Fonctionnalités Puissantes</h2>
          <p class="text-xl text-gray-600">Tout ce dont vous avez besoin pour votre marketing digital</p>
        </div>
        <div class="grid md:grid-cols-3 gap-8">
          <div v-for="feature in features" :key="feature.title" class="bg-white rounded-2xl p-8 shadow-lg card-hover">
            <div class="w-16 h-16 gradient-bg rounded-xl flex items-center justify-center mb-6">
              <span class="text-3xl">{{ feature.icon }}</span>
            </div>
            <h3 class="text-2xl font-bold mb-3">{{ feature.title }}</h3>
            <p class="text-gray-600">{{ feature.description }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="py-20 gradient-bg">
      <div class="container mx-auto px-6 text-center">
        <h2 class="text-4xl font-bold text-white mb-6">Prêt à Transformer Votre Marketing ?</h2>
        <p class="text-xl text-white/90 mb-10">Rejoignez des milliers d'entreprises qui utilisent notre IA</p>
        <router-link to="/register" class="inline-block px-8 py-4 bg-white text-primary-600 rounded-xl font-semibold hover:shadow-2xl transition">
          Commencer Maintenant
        </router-link>
      </div>
    </section>
  </div>
</template>

<script setup>
const features = [
  {
    icon: '🎨',
    title: 'Génération d\'Images IA',
    description: 'Créez des visuels professionnels avec Stable Diffusion et DALL-E',
  },
  {
    icon: '🎥',
    title: 'Vidéos Publicitaires',
    description: 'Générez des vidéos marketing automatiquement',
  },
  {
    icon: '🎤',
    title: 'Voix Off IA',
    description: 'Text-to-Speech avec voix naturelles',
  },
  {
    icon: '📝',
    title: 'Copywriting IA',
    description: 'Contenu marketing optimisé SEO',
  },
  {
    icon: '📊',
    title: 'CRM Intelligent',
    description: 'Gestion des leads et pipelines de vente',
  },
  {
    icon: '🎯',
    title: 'Stratégie IA',
    description: 'Recommandations personnalisées',
  },
]
</script>
