<!-- Course concepts a breakdown maps to: <Concepts :items="['Grounding', 'Change Blindness']" /> -->
<script setup lang="ts">
defineProps<{ items: string[] }>()
</script>

<template>
  <div class="concepts">
    <span v-for="c in items" :key="c">{{ c }}</span>
  </div>
</template>
