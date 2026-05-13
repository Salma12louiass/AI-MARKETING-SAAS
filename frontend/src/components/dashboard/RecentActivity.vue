<template>
  <div class="space-y-4">
    <div v-for="activity in activities" :key="activity.time" class="flex items-center justify-between p-4 bg-gray-50 dark:bg-dark-100 rounded-xl">
      <div class="flex items-center space-x-4">
        <div class="w-10 h-10 rounded-full bg-gray-200 dark:bg-dark-300 flex items-center justify-center">
          <span class="text-xl">{{ getActivityIcon(activity.action) }}</span>
        </div>
        <div>
          <p class="font-medium text-gray-900 dark:text-white">{{ activity.action }}</p>
          <p class="text-sm text-gray-500">{{ activity.user }} • {{ activity.time }}</p>
        </div>
      </div>
      <div class="text-right">
        <p class="font-medium text-primary-600">{{ activity.credits > 0 ? `-${activity.credits} crédits` : 'Gratuit' }}</p>
        <p class="text-xs" :class="statusClass(activity.status)">{{ activity.status }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  activities: Array
})

const getActivityIcon = (action) => {
  const icons = {
    'Génération d\'image': '🎨',
    'Création de vidéo': '🎥',
    'Export CRM': '📊'
  }
  return icons[action] || '📝'
}

const statusClass = (status) => {
  const classes = {
    completed: 'text-green-500',
    processing: 'text-yellow-500',
    failed: 'text-red-500'
  }
  return classes[status] || 'text-gray-500'
}
</script>
