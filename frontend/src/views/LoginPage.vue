<!-- LoginPage.vue - Version Moderne Sans Scroll -->
<template>
  <div class="login-page">
    <!-- Background Animé -->
    <div class="background">
      <div class="gradient-sphere sphere-1"></div>
      <div class="gradient-sphere sphere-2"></div>
      <div class="gradient-sphere sphere-3"></div>
    </div>

    <div class="login-container">
      <!-- Logo -->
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

      <!-- Formulaire -->
      <div class="form-card">
        <div class="form-header">
          <h1>Bienvenue</h1>
          <p>Connectez-vous à votre compte</p>
        </div>

        <form @submit.prevent="handleLogin" class="login-form">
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

          <div class="input-group">
            <div class="input-icon">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M4.16667 8.33333V5.83333C4.16667 3.53214 5.7655 1.25 8.33333 1.25C10.9012 1.25 12.5 3.53214 12.5 5.83333V8.33333M14.1667 18.75H2.5C1.57917 18.75 0.833333 18.0042 0.833333 17.0833V10C0.833333 9.07917 1.57917 8.33333 2.5 8.33333H14.1667C15.0875 8.33333 15.8333 9.07917 15.8333 10V17.0833C15.8333 18.0042 15.0875 18.75 14.1667 18.75Z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
              </svg>
            </div>
            <input
              :type="showPassword ? 'text' : 'password'"
              v-model="form.password"
              placeholder="Mot de passe"
              class="form-input"
            />
            <button type="button" class="password-toggle" @click="showPassword = !showPassword">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M2.5 10C2.5 10 5 4.16666 10 4.16666C15 4.16666 17.5 10 17.5 10C17.5 10 15 15.8333 10 15.8333C5 15.8333 2.5 10 2.5 10Z" stroke="currentColor" stroke-width="1.5"/>
                <circle cx="10" cy="10" r="2.5" stroke="currentColor" stroke-width="1.5"/>
              </svg>
            </button>
          </div>

          <div class="form-options">
            <label class="checkbox">
              <input type="checkbox" v-model="rememberMe">
              <span>Se souvenir de moi</span>
            </label>
            <button type="button" class="forgot-password" @click="showForgotPassword = true">
              Mot de passe oublié ?
            </button>
          </div>

          <div v-if="errorMessage" class="error-message">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <circle cx="10" cy="10" r="9" stroke="currentColor" stroke-width="1.5"/>
              <path d="M10 6V10M10 14H10.008" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
            {{ errorMessage }}
          </div>

          <button type="submit" :disabled="isLoading" class="submit-btn">
            <span v-if="isLoading" class="spinner"></span>
            <span v-else>Se connecter</span>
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

        <p class="signup-link">
          Pas encore de compte ?
          <router-link to="/register">Créer un compte gratuitement →</router-link>
        </p>
      </div>

      <!-- Compte de test -->
      <div class="test-account">
        <div class="test-badge">🧪 Compte de test</div>
        <div class="test-credentials">
          <span>jean@test.com</span>
          <span class="separator">/</span>
          <span>Password123</span>
        </div>
      </div>
    </div>

    <!-- Modal Mot de passe oublié -->
    <div v-if="showForgotPassword" class="modal" @click.self="showForgotPassword = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>Réinitialiser le mot de passe</h3>
          <button class="modal-close" @click="showForgotPassword = false">×</button>
        </div>
        <div class="modal-body">
          <p>Entrez votre email pour recevoir un lien de réinitialisation</p>
          <input type="email" v-model="resetEmail" placeholder="votre@email.com" class="modal-input">
          <div v-if="resetMessage" class="reset-message">{{ resetMessage }}</div>
        </div>
        <div class="modal-footer">
          <button @click="sendResetLink" class="modal-btn">Envoyer</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()

const form = ref({
  email: 'jean@test.com',
  password: 'Password123',
})
const isLoading = ref(false)
const errorMessage = ref('')
const showPassword = ref(false)
const rememberMe = ref(false)
const showForgotPassword = ref(false)
const resetEmail = ref('')
const resetMessage = ref('')

const handleLogin = async () => {
  isLoading.value = true
  errorMessage.value = ''

  const result = await authStore.login(form.value)

  if (result.success) {
    window.location.href = '/dashboard'
  } else {
    errorMessage.value = result.error || 'Email ou mot de passe incorrect'
    isLoading.value = false
  }
}

const sendResetLink = () => {
  if (resetEmail.value) {
    resetMessage.value = 'Un lien de réinitialisation a été envoyé à ' + resetEmail.value
    setTimeout(() => {
      showForgotPassword.value = false
      resetMessage.value = ''
      resetEmail.value = ''
    }, 3000)
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #0a0a0f;
  position: relative;
  overflow: hidden;
}

/* Background Animé */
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

/* Container */
.login-container {
  position: relative;
  z-index: 10;
  width: 100%;
  max-width: 480px;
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

/* Form Card */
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

.login-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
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

.password-toggle {
  position: absolute;
  right: 16px;
  background: none;
  border: none;
  color: #71717a;
  cursor: pointer;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.checkbox {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #a1a1aa;
  cursor: pointer;
}

.checkbox input {
  width: 16px;
  height: 16px;
  cursor: pointer;
}

.forgot-password {
  background: none;
  border: none;
  color: #6366f1;
  font-size: 14px;
  cursor: pointer;
  transition: opacity 0.3s;
}

.forgot-password:hover {
  opacity: 0.8;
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

.signup-link {
  text-align: center;
  margin-top: 32px;
  color: #a1a1aa;
}

.signup-link a {
  color: #6366f1;
  text-decoration: none;
  font-weight: 500;
}

.signup-link a:hover {
  text-decoration: underline;
}

.test-account {
  margin-top: 24px;
  text-align: center;
  padding: 16px;
  background: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: 16px;
}

.test-badge {
  font-size: 12px;
  color: #6366f1;
  margin-bottom: 8px;
}

.test-credentials {
  display: flex;
  justify-content: center;
  gap: 8px;
  color: #a1a1aa;
  font-size: 13px;
  font-family: monospace;
}

.separator {
  color: #52525b;
}

/* Modal */
.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: #1a1a2e;
  border-radius: 24px;
  width: 90%;
  max-width: 400px;
  overflow: hidden;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.modal-header h3 {
  color: white;
  font-size: 18px;
}

.modal-close {
  background: none;
  border: none;
  color: #a1a1aa;
  font-size: 24px;
  cursor: pointer;
}

.modal-body {
  padding: 24px;
}

.modal-body p {
  color: #a1a1aa;
  margin-bottom: 16px;
}

.modal-input {
  width: 100%;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  color: white;
}

.reset-message {
  margin-top: 12px;
  padding: 10px;
  background: rgba(34, 197, 94, 0.1);
  border-radius: 8px;
  color: #22c55e;
  font-size: 14px;
}

.modal-footer {
  padding: 16px 24px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.modal-btn {
  width: 100%;
  padding: 12px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  border: none;
  border-radius: 12px;
  color: white;
  font-weight: 600;
  cursor: pointer;
}

@media (max-width: 480px) {
  .form-card {
    padding: 24px;
  }

  .social-buttons {
    flex-direction: column;
  }
}
</style>
