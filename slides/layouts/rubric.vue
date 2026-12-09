<!--
  Section divider that quotes the rubric.
  Frontmatter: section (the section name), points (e.g. "2 points").
  Body: the rubric bullets as a Markdown list.
-->
<script setup lang="ts">
defineProps<{ section?: string; points?: string }>()
</script>

<template>
  <div class="slidev-layout rubric-layout">
    <div class="rubric-side">
      <div class="rubric-points">{{ points }}</div>
      <h1 class="rubric-title">{{ section }}</h1>
    </div>
    <div class="rubric-main">
      <div class="rubric-head">What the rubric requires</div>
      <slot />
    </div>
  </div>
</template>

<style scoped>
.rubric-layout { display: grid; grid-template-columns: 300px 1fr; gap: 44px; align-items: center; padding: 0 56px 0 0; }
.rubric-side { background: var(--accent); color: #fff; align-self: stretch; display: flex; flex-direction: column; justify-content: center; padding: 0 30px 0 56px; }
.rubric-points { font-size: 17px; font-weight: 650; letter-spacing: 0.06em; text-transform: uppercase; opacity: 0.85; margin-bottom: 10px; }
.rubric-title { color: #fff !important; font-size: 38px !important; margin: 0 !important; }
.rubric-head { font-size: 15px; font-weight: 650; letter-spacing: 0.06em; text-transform: uppercase; color: var(--accent); margin-bottom: 14px; }
.rubric-main :deep(li) { font-size: 21px; margin-bottom: 12px; line-height: 1.35; }
.rubric-main :deep(blockquote) { border-left: 4px solid var(--accent); padding: 4px 0 4px 16px; margin: 4px 0 16px; font-size: 21px; font-style: italic; }
</style>
