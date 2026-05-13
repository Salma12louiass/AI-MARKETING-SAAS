import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth.js'

export function useAuth() {
  const auth = useAuthStore()

  const isAuthenticated = computed(() => !!auth.token)

  return {
    auth,
    isAuthenticated,
  }
}
