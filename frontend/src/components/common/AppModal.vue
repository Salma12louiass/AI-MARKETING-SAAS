<template>
  <div class="modal-backdrop">
    <div class="modal-content"><slot /></div>
  </div>
</template>

<script setup>
</script>

<style scoped>
.modal-backdrop {
  position: fixed;
  inset: 0;
  display: grid;
  place-items: center;
  background: rgba(15, 23, 42, 0.55);
}

.modal-content {
  width: min(95vw, 640px);
  background: white;
  border-radius: 1rem;
  padding: 2rem;
}
</style>
