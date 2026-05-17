<!-- HomePage.vue - Version Ultra Moderne -->
<template>
  <div class="homepage">
    <!-- Navbar Moderne -->
    <nav class="navbar" :class="{ 'scrolled': isScrolled }">
      <div class="container">
        <div class="nav-content">
          <div class="logo">
            <div class="logo-icon">
              <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M16 2L2 9L16 16L30 9L16 2Z" stroke="url(#gradient)" stroke-width="2" fill="none"/>
                <path d="M2 16L16 23L30 16" stroke="url(#gradient)" stroke-width="2" fill="none"/>
                <path d="M2 23L16 30L30 23" stroke="url(#gradient)" stroke-width="2" fill="none"/>
                <defs>
                  <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#6366f1"/>
                    <stop offset="100%" stop-color="#8b5cf6"/>
                  </linearGradient>
                </defs>
              </svg>
            </div>
            <span class="logo-text">Brand<span class="highlight">Kit</span></span>
          </div>

          <div class="nav-links">
            <a href="#features">Fonctionnalités</a>
            <a href="#pricing">Tarifs</a>
            <a href="#testimonials">Avis</a>
            <a href="#about">À propos</a>
          </div>

          <div class="nav-buttons">
            <router-link to="/login" class="btn-login">Se connecter</router-link>
            <router-link to="/register" class="btn-primary">Essai gratuit →</router-link>
          </div>

          <button class="mobile-menu" @click="mobileMenuOpen = !mobileMenuOpen">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
              <path d="M3 12H21M3 6H21M3 18H21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
        </div>
      </div>
    </nav>

    <!-- Hero Section -->
    <section class="hero">
      <div class="container">
        <div class="hero-grid">
          <div class="hero-content">
            <div class="badge">
              <span class="badge-icon">✨</span>
              <span>Génération IA Avancée</span>
            </div>

            <h1 class="hero-title">
              Créez des campagnes
              <span class="gradient-text">marketing</span>
              qui convertissent
            </h1>

            <p class="hero-description">
              Générez des publicités, vidéos, images et contenus en quelques secondes
              grâce à notre intelligence artificielle de dernière génération.
            </p>

            <div class="hero-buttons">
              <router-link to="/register" class="btn-hero-primary">
                Commencer gratuitement
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                  <path d="M4.16666 10H15.8333M15.8333 10L10 4.16669M15.8333 10L10 15.8334" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </router-link>
              <button class="btn-hero-secondary">
                Voir la démo
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                  <path d="M7.5 4.16669L14.1667 10L7.5 15.8334" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </button>
            </div>

            <div class="trust-badge">
              <div class="trust-avatars">
                <div class="avatar">JD</div>
                <div class="avatar">SM</div>
                <div class="avatar">AL</div>
                <div class="avatar">+2k</div>
              </div>
              <div class="trust-text">
                <strong>2,000+</strong> créatifs nous font confiance
              </div>
            </div>
          </div>

          <div class="hero-visual">
            <div class="floating-card card-1">
              <div class="card-preview">
                <div class="preview-image gradient-bg"></div>
                <div class="preview-content">
                  <div class="preview-line"></div>
                  <div class="preview-line short"></div>
                </div>
              </div>
            </div>
            <div class="floating-card card-2">
              <div class="stat">
                <span class="stat-number">2.5x</span>
                <span class="stat-label">Plus de conversions</span>
              </div>
            </div>
            <div class="floating-card card-3">
              <div class="ai-status">
                <span class="pulse"></span>
                <span>IA en ligne</span>
              </div>
            </div>
            <div class="gradient-orb orb-1"></div>
            <div class="gradient-orb orb-2"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- Stats Section -->
    <section class="stats">
      <div class="container">
        <div class="stats-grid">
          <div class="stat-item">
            <div class="stat-value">10M+</div>
            <div class="stat-label">Contenus générés</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <div class="stat-value">50k+</div>
            <div class="stat-label">Utilisateurs actifs</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <div class="stat-value">98%</div>
            <div class="stat-label">Satisfaction client</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Features Section -->
    <section id="features" class="features">
      <div class="container">
        <div class="section-header">
          <span class="section-badge">Fonctionnalités</span>
          <h2 class="section-title">Tout ce dont vous avez besoin en <span class="gradient-text">un seul endroit</span></h2>
          <p class="section-description">Une suite complète d'outils IA pour votre marketing digital</p>
        </div>

        <div class="features-grid">
          <div v-for="(feature, index) in features" :key="index" class="feature-card" :style="{ animationDelay: `${index * 0.1}s` }">
            <div class="feature-icon">
              {{ feature.icon }}
            </div>
            <h3 class="feature-title">{{ feature.title }}</h3>
            <p class="feature-description">{{ feature.description }}</p>
            <div class="feature-link">En savoir plus →</div>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="cta">
      <div class="container">
        <div class="cta-card">
          <div class="cta-content">
            <h2 class="cta-title">Prêt à booster votre marketing ?</h2>
            <p class="cta-description">Rejoignez 50,000+ entreprises qui utilisent BrandKit au quotidien</p>
            <div class="cta-buttons">
              <router-link to="/register" class="btn-cta-primary">
                Commencer l'essai gratuit
              </router-link>
              <button class="btn-cta-secondary">
                Programmer une démo
              </button>
            </div>
            <div class="cta-note">Essai 14 jours gratuit. Sans engagement.</div>
          </div>
          <div class="cta-visual">
            <div class="cta-glow"></div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const isScrolled = ref(false)
const mobileMenuOpen = ref(false)

const handleScroll = () => {
  isScrolled.value = window.scrollY > 50
}

onMounted(() => {
  window.addEventListener('scroll', handleScroll)
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
})

const features = [
  {
    icon: '🎨',
    title: 'Génération d\'Images',
    description: 'Créez des visuels professionnels avec Stable Diffusion en quelques secondes'
  },
  {
    icon: '🎥',
    title: 'Vidéos Marketing',
    description: 'Générez automatiquement des vidéos publicitaires optimisées pour les réseaux sociaux'
  },
  {
    icon: '🎤',
    title: 'Voix Off IA',
    description: 'Synthèse vocale naturelle dans plus de 30 langues avec clonage vocal avancé'
  },
  {
    icon: '📝',
    title: 'Copywriting IA',
    description: 'Rédigez des textes marketing percutants et optimisés SEO instantanément'
  },
  {
    icon: '📊',
    title: 'CRM Intelligent',
    description: 'Gérez vos leads et pipelines de vente avec recommandations IA'
  },
  {
    icon: '🎯',
    title: 'Stratégie IA',
    description: 'Recommandations personnalisées basées sur vos données de performance'
  }
]
</script>

<style scoped>
.homepage {
  background: #0a0a0f;
  min-height: 100vh;
  overflow-x: hidden;
}

.container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 24px;
}

/* Navbar */
.navbar {
  position: fixed;
  top: 0;
  width: 100%;
  z-index: 1000;
  transition: all 0.4s ease;
  padding: 20px 0;
}

.navbar.scrolled {
  background: rgba(10, 10, 15, 0.9);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding: 16px 0;
}

.nav-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
}

.logo-icon {
  width: 40px;
  height: 40px;
}

.logo-text {
  font-size: 24px;
  font-weight: 700;
  color: white;
}

.logo-text .highlight {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.nav-links {
  display: flex;
  gap: 32px;
}

.nav-links a {
  color: #a1a1aa;
  text-decoration: none;
  transition: color 0.3s ease;
  font-weight: 500;
}

.nav-links a:hover {
  color: white;
}

.nav-buttons {
  display: flex;
  gap: 12px;
  align-items: center;
}

.btn-login {
  padding: 8px 20px;
  color: white;
  text-decoration: none;
  font-weight: 500;
  transition: opacity 0.3s;
}

.btn-login:hover {
  opacity: 0.8;
}

.btn-primary {
  padding: 8px 20px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  border-radius: 40px;
  color: white;
  text-decoration: none;
  font-weight: 500;
  transition: all 0.3s;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.4);
}

.mobile-menu {
  display: none;
  background: none;
  border: none;
  color: white;
  cursor: pointer;
}

/* Hero Section */
.hero {
  padding: 120px 0 80px;
  position: relative;
  overflow: hidden;
}

.hero-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
}

.badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: 40px;
  padding: 6px 16px;
  margin-bottom: 24px;
}

.badge-icon {
  font-size: 14px;
}

.badge span {
  color: #a1a1aa;
  font-size: 14px;
}

.hero-title {
  font-size: 64px;
  font-weight: 800;
  line-height: 1.1;
  color: white;
  margin-bottom: 24px;
}

.gradient-text {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.hero-description {
  font-size: 18px;
  line-height: 1.6;
  color: #a1a1aa;
  margin-bottom: 32px;
}

.hero-buttons {
  display: flex;
  gap: 16px;
  margin-bottom: 48px;
}

.btn-hero-primary {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  padding: 14px 32px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  border-radius: 40px;
  color: white;
  text-decoration: none;
  font-weight: 600;
  transition: all 0.3s;
}

.btn-hero-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 20px 30px -10px rgba(99, 102, 241, 0.4);
}

.btn-hero-secondary {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  padding: 14px 32px;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 40px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-hero-secondary:hover {
  background: rgba(255, 255, 255, 0.05);
  border-color: rgba(255, 255, 255, 0.3);
}

.trust-badge {
  display: flex;
  align-items: center;
  gap: 16px;
}

.trust-avatars {
  display: flex;
  align-items: center;
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 14px;
  margin-right: -8px;
  border: 2px solid #0a0a0f;
}

.trust-text {
  color: #a1a1aa;
}

.trust-text strong {
  color: white;
}

/* Hero Visual */
.hero-visual {
  position: relative;
  height: 500px;
}

.floating-card {
  position: absolute;
  background: rgba(20, 20, 30, 0.8);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  padding: 20px;
  animation: float 3s ease-in-out infinite;
}

.card-1 {
  top: 50px;
  right: 50px;
  width: 280px;
  animation-delay: 0s;
}

.card-2 {
  bottom: 50px;
  left: 20px;
  width: 200px;
  animation-delay: 1s;
}

.card-3 {
  bottom: 120px;
  right: 100px;
  width: 160px;
  animation-delay: 2s;
}

.card-preview .preview-image {
  width: 100%;
  height: 120px;
  border-radius: 12px;
  margin-bottom: 12px;
}

.gradient-bg {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
}

.preview-line {
  height: 8px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  margin-bottom: 8px;
}

.preview-line.short {
  width: 60%;
}

.stat-number {
  font-size: 32px;
  font-weight: 700;
  color: white;
  display: block;
}

.stat-label {
  font-size: 14px;
  color: #a1a1aa;
}

.ai-status {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #22c55e;
  font-size: 14px;
}

.pulse {
  width: 8px;
  height: 8px;
  background: #22c55e;
  border-radius: 50%;
  animation: pulse 1.5s ease-in-out infinite;
}

.gradient-orb {
  position: absolute;
  width: 300px;
  height: 300px;
  border-radius: 50%;
  filter: blur(80px);
  z-index: -1;
}

.orb-1 {
  top: -50px;
  right: -100px;
  background: rgba(99, 102, 241, 0.3);
}

.orb-2 {
  bottom: -50px;
  left: -100px;
  background: rgba(139, 92, 246, 0.3);
}

/* Stats Section */
.stats {
  padding: 60px 0;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.stats-grid {
  display: flex;
  justify-content: space-around;
  align-items: center;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 48px;
  font-weight: 800;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  margin-bottom: 8px;
}

.stat-label {
  color: #a1a1aa;
}

.stat-divider {
  width: 1px;
  height: 40px;
  background: rgba(255, 255, 255, 0.1);
}

/* Features Section */
.features {
  padding: 100px 0;
}

.section-header {
  text-align: center;
  margin-bottom: 60px;
}

.section-badge {
  display: inline-block;
  padding: 4px 12px;
  background: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: 40px;
  color: #6366f1;
  font-size: 14px;
  margin-bottom: 16px;
}

.section-title {
  font-size: 48px;
  font-weight: 700;
  color: white;
  margin-bottom: 16px;
}

.section-description {
  font-size: 18px;
  color: #a1a1aa;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 32px;
}

.feature-card {
  background: rgba(20, 20, 30, 0.5);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 24px;
  padding: 32px;
  transition: all 0.3s;
  animation: fadeInUp 0.6s ease-out both;
}

.feature-card:hover {
  transform: translateY(-8px);
  border-color: rgba(99, 102, 241, 0.3);
  background: rgba(20, 20, 30, 0.8);
}

.feature-icon {
  font-size: 48px;
  margin-bottom: 20px;
}

.feature-title {
  font-size: 22px;
  font-weight: 600;
  color: white;
  margin-bottom: 12px;
}

.feature-description {
  color: #a1a1aa;
  line-height: 1.6;
  margin-bottom: 20px;
}

.feature-link {
  color: #6366f1;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s;
}

.feature-link:hover {
  transform: translateX(4px);
}

/* CTA Section */
.cta {
  padding: 100px 0;
}

.cta-card {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(139, 92, 246, 0.1));
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 48px;
  padding: 64px;
  position: relative;
  overflow: hidden;
}

.cta-content {
  text-align: center;
  position: relative;
  z-index: 2;
}

.cta-title {
  font-size: 48px;
  font-weight: 700;
  color: white;
  margin-bottom: 16px;
}

.cta-description {
  font-size: 18px;
  color: #a1a1aa;
  margin-bottom: 32px;
}

.cta-buttons {
  display: flex;
  gap: 16px;
  justify-content: center;
  margin-bottom: 20px;
}

.btn-cta-primary {
  padding: 14px 32px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  border-radius: 40px;
  color: white;
  text-decoration: none;
  font-weight: 600;
  transition: all 0.3s;
}

.btn-cta-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.4);
}

.btn-cta-secondary {
  padding: 14px 32px;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 40px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-cta-secondary:hover {
  background: rgba(255, 255, 255, 0.05);
}

.cta-note {
  color: #71717a;
  font-size: 14px;
}

.cta-visual {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  overflow: hidden;
}

.cta-glow {
  position: absolute;
  width: 500px;
  height: 500px;
  background: radial-gradient(circle, rgba(99, 102, 241, 0.3), transparent);
  top: -250px;
  right: -250px;
  border-radius: 50%;
}

/* Animations */
@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-20px); }
}

@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.5; transform: scale(1.2); }
}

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

/* Responsive */
@media (max-width: 768px) {
  .nav-links, .nav-buttons {
    display: none;
  }

  .mobile-menu {
    display: block;
  }

  .hero-grid {
    grid-template-columns: 1fr;
  }

  .hero-title {
    font-size: 40px;
  }

  .features-grid {
    grid-template-columns: 1fr;
  }

  .stats-grid {
    flex-direction: column;
    gap: 20px;
  }

  .stat-divider {
    width: 60px;
    height: 1px;
  }

  .cta-buttons {
    flex-direction: column;
  }

  .cta-card {
    padding: 32px;
  }

  .cta-title {
    font-size: 32px;
  }
}
</style>
