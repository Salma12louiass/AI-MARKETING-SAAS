<template>
  <div class="bg-white dark:bg-dark-200 rounded-2xl p-6 shadow-sm hover:shadow-md transition-shadow">
    <div class="flex items-center justify-between mb-4">
      <span class="text-3xl">{{ icon }}</span>
      <span v-if="trend" class="text-sm font-semibold" :class="trendClass">{{ trend }}</span>
    </div>
    <h3 class="text-gray-600 dark:text-gray-400 text-sm mb-1">{{ title }}</h3>
    <p class="text-2xl font-bold text-gray-900 dark:text-white">{{ value }}</p>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: String,
  value: [String, Number],
  icon: String,
  trend: String,
  color: String
})

const trendClass = computed(() => {
  if (!props.trend) return ''
  const isPositive = props.trend.startsWith('+')
  return isPositive ? 'text-green-500' : 'text-red-500'
})
</script>
