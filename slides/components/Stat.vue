<!-- A big number with a label under it: <Stat num="2/15" label="task success" /> -->
<script setup lang="ts">
defineProps<{ num: string; label: string }>()
</script>

<template>
  <div class="stat">
    <div class="stat-num">{{ num }}</div>
    <div class="stat-label"><slot>{{ label }}</slot></div>
  </div>
</template>
