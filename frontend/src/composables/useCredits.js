import { useCreditsStore } from '@/stores/credits.js'

export function useCredits() {
  const credits = useCreditsStore()

  return {
    credits,
    useCredits: credits.consume,
  }
}
