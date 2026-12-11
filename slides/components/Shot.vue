<!-- A screenshot with the small grey label above it: <Shot label="Us · Oct 9" src="/x.png" /> -->
<script setup lang="ts">
defineProps<{ src: string; label?: string; alt?: string; h?: number }>()
</script>

<template>
  <div class="shot">
    <div v-if="label" class="shot-label">{{ label }}</div>
    <img :src="src" :alt="alt || label || ''" :style="h ? { height: h + 'px', width: 'auto' } : {}" />
  </div>
</template>
