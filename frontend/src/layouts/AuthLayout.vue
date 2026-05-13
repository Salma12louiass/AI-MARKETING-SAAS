<template>
  <main class="auth-layout">
    <slot />
  </main>
</template>

<script setup>
</script>

<style scoped>
.auth-layout {
  min-height: 100vh;
  display: grid;
  place-items: center;
  background: #f9fafb;
  padding: 2rem;
}
</style>
