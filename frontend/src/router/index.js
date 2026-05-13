import { createRouter, createWebHistory } from 'vue-router'
import HomePage from '../views/HomePage.vue'
import LoginPage from '../views/LoginPage.vue'
import RegisterPage from '../views/RegisterPage.vue'
import DashboardPage from '../views/DashboardPage.vue'
import DefaultLayout from '../layouts/DefaultLayout.vue'

const routes = [
  { path: '/', name: 'home', component: HomePage },
  { path: '/login', name: 'login', component: LoginPage },
  { path: '/register', name: 'register', component: RegisterPage },
  {
    path: '/dashboard',
    component: DefaultLayout,
    meta: { requiresAuth: true },
    children: [
      { path: '', name: 'dashboard', component: DashboardPage },
      { path: 'profile', name: 'profile', component: () => import('../views/ProfilePage.vue') },
      { path: 'settings', name: 'settings', component: () => import('../views/SettingsPage.vue') },
      { path: 'billing', name: 'billing', component: () => import('../views/BillingPage.vue') },
      { path: 'image-generation', name: 'image-generation', component: () => import('../views/ImageGenerationPage.vue') },
      { path: 'video-generation', name: 'video-generation', component: () => import('../views/VideoGenerationPage.vue') },
      { path: 'audio-generation', name: 'audio-generation', component: () => import('../views/AudioGenerationPage.vue') },
      { path: 'text-generation', name: 'text-generation', component: () => import('../views/TextGenerationPage.vue') },
      { path: 'crm', name: 'crm', component: () => import('../views/CrmPage.vue') },
      { path: 'branding', name: 'branding', component: () => import('../views/BrandingPage.vue') },
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// Guard de navigation
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)

  console.log('=== ROUTER GUARD ===')
  console.log('Path:', to.path)
  console.log('Token exists:', !!token)
  console.log('Requires auth:', requiresAuth)

  if (requiresAuth && !token) {
    console.log('Redirecting to login')
    next('/login')
  } else if ((to.path === '/login' || to.path === '/register') && token) {
    console.log('Already logged in, redirecting to dashboard')
    next('/dashboard')
  } else {
    next()
  }
})

export default router
