<template>
  <div class="auth-layout">
    <!-- Background animé -->
    <div class="background-animation">
      <div class="gradient-sphere sphere-1"></div>
      <div class="gradient-sphere sphere-2"></div>
      <div class="gradient-sphere sphere-3"></div>
      <div class="gradient-sphere sphere-4"></div>
    </div>

    <!-- Grid pattern overlay -->
    <div class="grid-overlay"></div>

    <!-- Logo flottant -->
    <div class="floating-logo">
      <div class="logo-wrapper">
        <div class="logo-icon">
          <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M16 2L2 9L16 16L30 9L16 2Z" stroke="url(#gradient)" stroke-width="2" fill="none"/>
            <path d="M2 16L16 23L30 16" stroke="url(#gradient)" stroke-width="2" fill="none"/>
            <path d="M2 23L16 30L30 23" stroke="url(#gradient)" stroke-width="2" fill="none"/>
            <defs>
              <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#3b82f6"/>
                <stop offset="100%" stop-color="#8b5cf6"/>
              </linearGradient>
            </defs>
          </svg>
        </div>
        <span class="logo-text">Brand<span class="highlight">Kit</span></span>
      </div>
    </div>

    <!-- Particle effect (optionnel) -->
    <div class="particles">
      <div v-for="i in 20" :key="i" class="particle" :style="getParticleStyle()"></div>
    </div>

    <!-- Content container -->
    <div class="auth-container">
      <div class="auth-card glass">
        <slot />
      </div>
    </div>

    <!-- Footer -->
    <footer class="auth-footer">
      <p class="text-sm text-gray-500">
        © 2026 BrandKit - Tous droits réservés
      </p>
      <div class="footer-links">
        <a href="#" class="text-xs text-gray-500 hover:text-primary-500 transition-colors">Conditions</a>
        <span class="text-gray-600">•</span>
        <a href="#" class="text-xs text-gray-500 hover:text-primary-500 transition-colors">Confidentialité</a>
        <span class="text-gray-600">•</span>
        <a href="#" class="text-xs text-gray-500 hover:text-primary-500 transition-colors">Support</a>
      </div>
    </footer>
  </div>
</template>

<script setup>
// Générer des styles aléatoires pour les particules
const getParticleStyle = () => {
  const size = Math.random() * 4 + 2
  const duration = Math.random() * 20 + 10
  const delay = Math.random() * 10
  const left = Math.random() * 100
  const top = Math.random() * 100

  return {
    width: `${size}px`,
    height: `${size}px`,
    left: `${left}%`,
    top: `${top}%`,
    animationDuration: `${duration}s`,
    animationDelay: `${delay}s`,
    opacity: Math.random() * 0.3 + 0.1
  }
}
</script>

<style scoped>
.auth-layout {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #0a0a0f;
  overflow: hidden;
}

/* Background animations */
.background-animation {
  position: absolute;
  inset: 0;
  overflow: hidden;
  z-index: 0;
}

.gradient-sphere {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  animation: floatSphere 20s ease-in-out infinite;
}

.sphere-1 {
  width: 500px;
  height: 500px;
  background: rgba(59, 130, 246, 0.3);
  top: -200px;
  left: -200px;
  animation-delay: 0s;
}

.sphere-2 {
  width: 400px;
  height: 400px;
  background: rgba(139, 92, 246, 0.3);
  bottom: -150px;
  right: -150px;
  animation-delay: -5s;
}

.sphere-3 {
  width: 350px;
  height: 350px;
  background: rgba(59, 130, 246, 0.2);
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation-delay: -10s;
}

.sphere-4 {
  width: 300px;
  height: 300px;
  background: rgba(139, 92, 246, 0.15);
  top: 20%;
  right: 10%;
  animation-delay: -15s;
}

@keyframes floatSphere {
  0%, 100% {
    transform: translate(0, 0) scale(1);
  }
  33% {
    transform: translate(30px, -30px) scale(1.1);
  }
  66% {
    transform: translate(-20px, 20px) scale(0.9);
  }
}

/* Grid overlay */
.grid-overlay {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(59, 130, 246, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(59, 130, 246, 0.03) 1px, transparent 1px);
  background-size: 50px 50px;
  pointer-events: none;
  z-index: 1;
}

/* Floating logo */
.floating-logo {
  position: absolute;
  top: 32px;
  left: 32px;
  z-index: 10;
  animation: fadeInDown 0.6s ease-out;
}

.logo-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
  background: rgba(20, 20, 30, 0.8);
  backdrop-filter: blur(10px);
  padding: 8px 20px 8px 16px;
  border-radius: 60px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.3s ease;
}

.logo-wrapper:hover {
  border-color: rgba(59, 130, 246, 0.3);
  transform: translateY(-2px);
}

.logo-icon {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(139, 92, 246, 0.2));
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-text {
  font-size: 20px;
  font-weight: 700;
  color: white;
}

.logo-text .highlight {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

/* Particles */
.particles {
  position: absolute;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
  z-index: 2;
}

.particle {
  position: absolute;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  border-radius: 50%;
  animation: floatParticle linear infinite;
  opacity: 0;
}

@keyframes floatParticle {
  0% {
    transform: translateY(100vh) rotate(0deg);
    opacity: 0;
  }
  10% {
    opacity: 0.5;
  }
  90% {
    opacity: 0.5;
  }
  100% {
    transform: translateY(-100vh) rotate(360deg);
    opacity: 0;
  }
}

/* Auth container */
.auth-container {
  position: relative;
  z-index: 10;
  width: 100%;
  max-width: 480px;
  margin: 0 auto;
  padding: 20px;
  animation: fadeInUp 0.6s ease-out;
}

.auth-card {
  background: rgba(20, 20, 30, 0.8);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 32px;
  padding: 40px;
  transition: all 0.3s ease;
}

.auth-card:hover {
  border-color: rgba(59, 130, 246, 0.3);
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
}

/* Footer */
.auth-footer {
  position: absolute;
  bottom: 24px;
  left: 0;
  right: 0;
  text-align: center;
  z-index: 10;
  animation: fadeInUp 0.6s ease-out 0.2s both;
}

.footer-links {
  display: flex;
  gap: 12px;
  justify-content: center;
  margin-top: 8px;
}

/* Animations */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeInDown {
  from {
    opacity: 0;
    transform: translateY(-30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Glass effect class (pour le slot) */
:deep(.glass-card) {
  background: transparent;
}

/* Responsive */
@media (max-width: 640px) {
  .auth-card {
    padding: 32px 24px;
  }

  .floating-logo {
    top: 20px;
    left: 20px;
  }

  .logo-wrapper {
    padding: 6px 16px 6px 12px;
  }

  .logo-icon {
    width: 32px;
    height: 32px;
  }

  .logo-text {
    font-size: 18px;
  }

  .auth-footer {
    bottom: 16px;
  }

  .footer-links {
    gap: 8px;
  }
}

/* Support pour les navigateurs qui ne supportent pas backdrop-filter */
@supports not (backdrop-filter: blur(20px)) {
  .auth-card {
    background: rgba(20, 20, 30, 0.95);
  }

  .logo-wrapper {
    background: rgba(20, 20, 30, 0.95);
  }
}

/* Animation d'entrée pour le contenu du slot */
:deep(.auth-form) {
  animation: fadeInUp 0.6s ease-out 0.1s both;
}
</style>
