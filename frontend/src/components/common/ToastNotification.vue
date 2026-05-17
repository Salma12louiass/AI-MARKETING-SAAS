<!-- frontend/src/components/common/ToastNotification.vue -->
<template>
  <div class="fixed top-4 right-4 z-50 space-y-3">
    <TransitionGroup
      enter-active-class="transform ease-out duration-300 transition"
      enter-from-class="translate-x-full opacity-0"
      enter-to-class="translate-x-0 opacity-100"
      leave-active-class="transform ease-in duration-200 transition"
      leave-from-class="translate-x-0 opacity-100"
      leave-to-class="translate-x-full opacity-0"
    >
      <div
        v-for="toast in toasts"
        :key="toast.id"
        class="min-w-[320px] max-w-md bg-white dark:bg-dark-200 rounded-lg shadow-lg border-l-4 overflow-hidden"
        :class="getToastBorderClass(toast.type)"
      >
        <div class="p-4">
          <div class="flex items-start">
            <div class="flex-shrink-0">
              <span class="text-2xl">{{ getToastIcon(toast.type) }}</span>
            </div>
            <div class="ml-3 flex-1">
              <p class="text-sm font-semibold text-gray-900 dark:text-white">
                {{ toast.title }}
              </p>
              <p class="mt-1 text-sm text-gray-600 dark:text-gray-400">
                {{ toast.message }}
              </p>
            </div>
            <div class="ml-4 flex-shrink-0">
              <button
                @click="removeToast(toast.id)"
                class="inline-flex text-gray-400 hover:text-gray-500 focus:outline-none"
              >
                <svg class="h-5 w-5" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
                </svg>
              </button>
            </div>
          </div>
        </div>
        <!-- Barre de progression -->
        <div class="h-1 bg-gray-100 dark:bg-dark-100">
          <div
            class="h-full transition-all duration-[3000ms] linear"
            :class="getToastProgressClass(toast.type)"
            :style="{ width: progressWidth }"
            @transitionend="removeToast(toast.id)"
          ></div>
        </div>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const toasts = ref([])
const progressWidth = ref('100%')
let toastId = 0

const getToastBorderClass = (type) => {
  const classes = {
    success: 'border-green-500',
    error: 'border-red-500',
    warning: 'border-yellow-500',
    info: 'border-blue-500'
  }
  return classes[type] || classes.info
}

const getToastIcon = (type) => {
  const icons = {
    success: '✅',
    error: '❌',
    warning: '⚠️',
    info: 'ℹ️'
  }
  return icons[type] || '📢'
}

const getToastProgressClass = (type) => {
  const classes = {
    success: 'bg-green-500',
    error: 'bg-red-500',
    warning: 'bg-yellow-500',
    info: 'bg-blue-500'
  }
  return classes[type] || classes.info
}

const addToast = (toast) => {
  const id = ++toastId
  const newToast = {
    id,
    title: toast.title,
    message: toast.message,
    type: toast.type || 'info',
    duration: toast.duration || 4000
  }

  toasts.value.push(newToast)

  // Auto-suppression après la durée
  setTimeout(() => {
    removeToast(id)
  }, newToast.duration)
}

const removeToast = (id) => {
  const index = toasts.value.findIndex(t => t.id === id)
  if (index !== -1) {
    toasts.value.splice(index, 1)
  }
}

// Exposer les méthodes globalement
onMounted(() => {
  window.toast = {
    success: (title, message, duration = 4000) => addToast({ title, message, type: 'success', duration }),
    error: (title, message, duration = 4000) => addToast({ title, message, type: 'error', duration }),
    warning: (title, message, duration = 4000) => addToast({ title, message, type: 'warning', duration }),
    info: (title, message, duration = 4000) => addToast({ title, message, type: 'info', duration })
  }
})

onUnmounted(() => {
  delete window.toast
})
</script>
