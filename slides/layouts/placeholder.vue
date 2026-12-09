<!--
  Near-empty slide to fill in later.
  Frontmatter: section (small label above the title), hint (one line on what goes here).
  Body: the title (# ...) and anything you add. Delete the dashed box once there is content.
-->
<script setup lang="ts">
defineProps<{ section?: string; hint?: string }>()
</script>

<template>
  <div class="slidev-layout placeholder-layout">
    <h3 v-if="section">{{ section }}</h3>
    <slot />
    <div v-if="hint" class="placeholder-box">
      <span>{{ hint }}</span>
    </div>
  </div>
</template>

<style scoped>
.placeholder-layout { display: flex; flex-direction: column; }
.placeholder-box { flex: 1; margin: 8px 0 18px; border: 2px dashed var(--line); border-radius: 10px; display: flex; align-items: center; justify-content: center; text-align: center; padding: 20px 40px; color: var(--muted); font-size: 22px; font-style: italic; }
</style>
