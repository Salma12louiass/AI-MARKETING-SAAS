<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-50 to-secondary-50">
    <div class="text-center max-w-md mx-auto px-6">
      <div class="text-9xl font-bold text-primary-600 mb-4">404</div>
      <h1 class="text-3xl font-bold text-gray-800 mb-4">Page non trouvée</h1>
      <p class="text-gray-600 mb-8">
        Désolé, la page que vous recherchez n'existe pas ou a été déplacée.
      </p>
      <div class="space-x-4">
        <router-link to="/" class="inline-block px-6 py-3 gradient-bg text-white rounded-lg hover:shadow-lg transition">
          Accueil
        </router-link>
        <router-link to="/dashboard" class="inline-block px-6 py-3 border-2 border-primary-600 text-primary-600 rounded-lg hover:bg-primary-50 transition">
          Dashboard
        </router-link>
      </div>
    </div>
  </div>
</template>
