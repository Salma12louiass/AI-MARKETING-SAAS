<template>
  <button class="app-button"><slot /></button>
</template>

<script setup>
</script>

<style scoped>
.app-button {
  padding: 0.75rem 1.25rem;
  border: none;
  border-radius: 0.75rem;
  background: #2563eb;
  color: white;
  cursor: pointer;
}
</style>
