<!-- Title slide. Frontmatter: kicker, names, date -->
<script setup lang="ts">
defineProps<{ kicker?: string; names?: string; date?: string }>()
</script>

<template>
  <div class="slidev-layout cover-layout">
    <div class="cover-bar" />
    <div class="cover-body">
      <div v-if="kicker" class="cover-kicker">{{ kicker }}</div>
      <slot />
      <div v-if="names" class="cover-names">{{ names }}</div>
      <div v-if="date" class="cover-date">{{ date }}</div>
    </div>
  </div>
</template>

<style scoped>
.cover-layout { display: flex; align-items: center; padding-left: 0; }
.cover-bar { width: 14px; align-self: stretch; background: var(--accent); margin: -36px 56px -40px 0; }
.cover-kicker { font-size: 18px; font-weight: 650; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); margin-bottom: 14px; }
.cover-body :deep(h1) { font-size: 76px; font-weight: 700; letter-spacing: -0.02em; margin: 0 0 22px; }
.cover-names { font-size: 26px; }
.cover-date { font-size: 20px; color: var(--muted); margin-top: 8px; }
</style>
