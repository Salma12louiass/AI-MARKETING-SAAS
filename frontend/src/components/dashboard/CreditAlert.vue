<template>
  <div v-if="percentage < 30" class="bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded-2xl p-6">
    <div class="flex items-center justify-between flex-wrap gap-4">
      <div class="flex items-center space-x-4">
        <span class="text-3xl">⚠️</span>
        <div>
          <h3 class="font-semibold text-gray-900 dark:text-white">Crédits IA faibles</h3>
          <p class="text-sm text-gray-600 dark:text-gray-400">Il vous reste {{ creditsLeft }} crédits sur {{ totalCredits }}</p>
        </div>
      </div>
      <button class="px-6 py-2 gradient-bg text-white rounded-lg hover:shadow-lg transition">
        Recharger maintenant
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  creditsLeft: Number,
  totalCredits: Number
})

const percentage = computed(() => (props.creditsLeft / props.totalCredits) * 100)
</script>
