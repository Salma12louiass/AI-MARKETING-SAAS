<!-- RegisterPage.vue - Version Moderne Sans Scroll -->
<template>
  <div class="register-page">
    <div class="background">
      <div class="gradient-sphere sphere-1"></div>
      <div class="gradient-sphere sphere-2"></div>
      <div class="gradient-sphere sphere-3"></div>
    </div>

    <div class="register-container">
      <div class="logo-section">
        <div class="logo">
          <div class="logo-icon">
            <svg width="40" height="40" viewBox="0 0 32 32" fill="none">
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
      </div>

      <div class="form-card">
        <div class="form-header">
          <h1>Créer un compte</h1>
          <p>Commencez votre essai gratuit de 14 jours</p>
        </div>

        <form @submit.prevent="handleRegister" class="register-form">
          <div class="form-row">
            <div class="input-group">
              <div class="input-icon">
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                  <path d="M16.6667 17.5V15.8333C16.6667 14.9493 16.3155 14.1014 15.6904 13.4763C15.0653 12.8512 14.2174 12.5 13.3333 12.5H6.66667C5.78261 12.5 4.93476 12.8512 4.30964 13.4763C3.68452 14.1014 3.33333 14.9493 3.33333 15.8333V17.5M13.3333 5.83333C13.3333 7.67428 11.8409 9.16667 10 9.16667C8.15905 9.16667 6.66667 7.67428 6.66667 5.83333C6.66667 3.99238 8.15905 2.5 10 2.5C11.8409 2.5 13.3333 3.99238 13.3333 5.83333Z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                </svg>
              </div>
              <input
                type="text"
                v-model="form.name"
                placeholder="Nom complet"
                class="form-input"
              />
            </div>
          </div>

          <div class="form-row">
            <div class="input-group">
              <div class="input-icon">
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                  <path d="M2.5 17.5L17.5 2.5M17.5 2.5H5.83333M17.5 2.5V14.1667" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                </svg>
              </div>
              <input
                type="email"
                v-model="form.email"
                placeholder="Email professionnel"
                class="form-input"
              />
            </div>
          </div>

          <div class="form-row">
            <div class="input-group">
              <div class="input-icon">
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                  <path d="M5 5.83333V5C5 3.67392 5.52678 2.40215 6.46447 1.46447C7.40215 0.526784 8.67392 0 10 0C11.3261 0 12.5979 0.526784 13.5355 1.46447C14.4732 2.40215 15 3.67392 15 5V5.83333M10 13.3333V10.8333M13.3333 18.3333H6.66667C5.78261 18.3333 4.93476 17.9821 4.30964 17.357C3.68452 16.7319 3.33333 15.8841 3.33333 15V7.5C3.33333 6.61594 3.68452 5.7681 4.30964 5.14298C4.93476 4.51786 5.78261 4.16667 6.66667 4.16667H13.3333C14.2174 4.16667 15.0653 4.51786 15.6904 5.14298C16.3155 5.7681 16.6667 6.61594 16.6667 7.5V15C16.6667 15.8841 16.3155 16.7319 15.6904 17.357C15.0653 17.9821 14.2174 18.3333 13.3333 18.3333Z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                </svg>
              </div>
              <input
                type="password"
                v-model="form.password"
                placeholder="Mot de passe"
                class="form-input"
              />
            </div>
          </div>

          <div class="form-row">
            <div class="input-group">
              <div class="input-icon">
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                  <path d="M16.6667 17.5V15.8333C16.6667 14.9493 16.3155 14.1014 15.6904 13.4763C15.0653 12.8512 14.2174 12.5 13.3333 12.5H6.66667C5.78261 12.5 4.93476 12.8512 4.30964 13.4763C3.68452 14.1014 3.33333 14.9493 3.33333 15.8333V17.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                  <path d="M9.99999 9.16667C12.3012 9.16667 14.1667 7.30119 14.1667 5C14.1667 2.69882 12.3012 0.833336 9.99999 0.833336C7.69881 0.833336 5.83333 2.69882 5.83333 5C5.83333 7.30119 7.69881 9.16667 9.99999 9.16667Z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                </svg>
              </div>
              <input
                type="text"
                v-model="form.company"
                placeholder="Nom de l'entreprise"
                class="form-input"
              />
            </div>
          </div>

          <label class="checkbox">
            <input type="checkbox" v-model="acceptTerms">
            <span>J'accepte les <a href="#">conditions d'utilisation</a> et la <a href="#">politique de confidentialité</a></span>
          </label>

          <div v-if="errorMessage" class="error-message">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <circle cx="10" cy="10" r="9" stroke="currentColor" stroke-width="1.5"/>
              <path d="M10 6V10M10 14H10.008" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
            {{ errorMessage }}
          </div>

          <button type="submit" :disabled="isLoading" class="submit-btn">
            <span v-if="isLoading" class="spinner"></span>
            <span v-else>Commencer gratuitement</span>
          </button>

          <div class="divider">
            <span>ou</span>
          </div>

          <div class="social-buttons">
            <button type="button" class="social-btn google">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M18.171 8.36788H17.5V8.33333H10V11.6667H14.7096C13.973 13.607 12.1343 15 10 15C7.23858 15 5 12.7614 5 10C5 7.23858 7.23858 5 10 5C11.283 5 12.4476 5.48333 13.3436 6.27375L15.6825 3.93492C14.1871 2.54942 12.2025 1.66667 10 1.66667C5.39754 1.66667 1.66669 5.3975 1.66669 10C1.66669 14.6025 5.39754 18.3333 10 18.3333C14.6025 18.3333 18.3334 14.6025 18.3334 10C18.3334 9.44375 18.275 8.90167 18.171 8.36788Z" fill="currentColor"/>
              </svg>
              Google
            </button>
            <button type="button" class="social-btn github">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M7.5 15.8333C7.5 15.8333 7.08333 15.8333 6.66667 15.8333C5.83333 15.8333 5 15 4.16667 14.1667C3.75 13.75 2.5 12.5 1.66667 12.5M12.5 18.3333V14.5833C12.5 13.75 12.9167 12.5 13.75 11.6667C15 10.4167 15.4167 9.16667 15.4167 7.5C15.4167 5.83333 14.5833 4.58333 12.9167 3.75C13.3333 2.5 13.3333 1.25 12.5 0.833333C11.6667 0.416667 10 1.25 8.75 2.08333C7.5 1.25 5.83333 0.833333 4.16667 1.25C3.33333 1.66667 3.33333 2.91667 3.75 4.16667C2.08333 5 1.25 6.25 1.25 7.91667C1.25 9.58333 1.66667 10.8333 2.91667 12.0833C3.75 12.9167 4.16667 13.75 4.16667 14.5833V18.3333" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
              </svg>
              GitHub
            </button>
          </div>
        </form>

        <p class="login-link">
          Déjà un compte ?
          <router-link to="/login">Se connecter →</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const form = ref({
  name: '',
  email: '',
  company: '',
  password: '',
})

const acceptTerms = ref(false)
const isLoading = ref(false)
const errorMessage = ref('')

const handleRegister = async () => {
  if (!acceptTerms.value) {
    errorMessage.value = 'Vous devez accepter les conditions d\'utilisation'
    return
  }

  if (form.value.password.length < 8) {
    errorMessage.value = 'Le mot de passe doit contenir au moins 8 caractères'
    return
  }

  isLoading.value = true
  errorMessage.value = ''

  const result = await authStore.register(form.value)

  if (result.success) {
    router.push('/dashboard')
  } else {
    errorMessage.value = result.error || 'Erreur lors de l\'inscription'
    isLoading.value = false
  }
}
</script>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #0a0a0f;
  position: relative;
  overflow: hidden;
}

.background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  overflow: hidden;
}

.gradient-sphere {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  animation: float 20s ease-in-out infinite;
}

.sphere-1 {
  width: 500px;
  height: 500px;
  background: rgba(99, 102, 241, 0.3);
  top: -200px;
  left: -200px;
}

.sphere-2 {
  width: 400px;
  height: 400px;
  background: rgba(139, 92, 246, 0.3);
  bottom: -100px;
  right: -100px;
  animation-delay: -5s;
}

.sphere-3 {
  width: 300px;
  height: 300px;
  background: rgba(99, 102, 241, 0.2);
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation-delay: -10s;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0); }
  50% { transform: translate(30px, 30px); }
}

.register-container {
  position: relative;
  z-index: 10;
  width: 100%;
  max-width: 520px;
  padding: 20px;
}

.logo-section {
  text-align: center;
  margin-bottom: 32px;
}

.logo {
  display: inline-flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  width: 48px;
  height: 48px;
}

.logo-text {
  font-size: 28px;
  font-weight: 700;
  color: white;
}

.logo-text .highlight {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.form-card {
  background: rgba(20, 20, 30, 0.8);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 32px;
  padding: 40px;
}

.form-header {
  text-align: center;
  margin-bottom: 32px;
}

.form-header h1 {
  font-size: 28px;
  font-weight: 700;
  color: white;
  margin-bottom: 8px;
}

.form-header p {
  color: #a1a1aa;
}

.register-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.input-group {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: 16px;
  color: #71717a;
}

.form-input {
  width: 100%;
  padding: 14px 16px 14px 48px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  color: white;
  font-size: 16px;
  transition: all 0.3s;
}

.form-input:focus {
  outline: none;
  border-color: #6366f1;
  background: rgba(255, 255, 255, 0.08);
}

.form-input::placeholder {
  color: #52525b;
}

.checkbox {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #a1a1aa;
  font-size: 14px;
  cursor: pointer;
  margin: 8px 0;
}

.checkbox input {
  width: 16px;
  height: 16px;
  cursor: pointer;
  flex-shrink: 0;
}

.checkbox a {
  color: #6366f1;
  text-decoration: none;
}

.checkbox a:hover {
  text-decoration: underline;
}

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

.submit-btn {
  padding: 14px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  border: none;
  border-radius: 16px;
  color: white;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.4);
}

.submit-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.spinner {
  width: 20px;
  height: 20px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  display: inline-block;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.divider {
  text-align: center;
  position: relative;
  margin: 8px 0;
}

.divider::before,
.divider::after {
  content: '';
  position: absolute;
  top: 50%;
  width: calc(50% - 30px);
  height: 1px;
  background: rgba(255, 255, 255, 0.1);
}

.divider::before {
  left: 0;
}

.divider::after {
  right: 0;
}

.divider span {
  background: transparent;
  padding: 0 16px;
  color: #71717a;
  font-size: 14px;
}

.social-buttons {
  display: flex;
  gap: 12px;
}

.social-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  color: white;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s;
}

.social-btn:hover {
  background: rgba(255, 255, 255, 0.1);
}

.login-link {
  text-align: center;
  margin-top: 32px;
  color: #a1a1aa;
}

.login-link a {
  color: #6366f1;
  text-decoration: none;
  font-weight: 500;
}

.login-link a:hover {
  text-decoration: underline;
}

@media (max-width: 480px) {
  .form-card {
    padding: 24px;
  }

  .social-buttons {
    flex-direction: column;
  }

  .checkbox span {
    font-size: 12px;
  }
}
</style>
