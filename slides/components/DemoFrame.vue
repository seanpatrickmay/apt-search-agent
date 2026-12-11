<!--
  A 16:9 video still with a play button: <DemoFrame caption="..." />
  With no src it shows a plain dark frame. Pass src="/demo-still.png" (a frame grabbed from the clip,
  saved in slides/public/) to show that frame under the play button. This is what the PDF shows.
-->
<script setup lang="ts">
defineProps<{ src?: string; caption?: string; height?: number }>()
</script>

<template>
  <figure class="demo-frame">
    <div class="df-screen" :style="{ height: (height ?? 360) + 'px' }">
      <img v-if="src" :src="src" alt="Still frame from the demo clip" />
      <div class="df-play" aria-hidden="true">
        <svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z" /></svg>
      </div>
      <div class="df-bar" aria-hidden="true" />
    </div>
    <figcaption v-if="caption">{{ caption }}</figcaption>
  </figure>
</template>

<style scoped>
.demo-frame { margin: 0 auto; display: flex; flex-direction: column; align-items: center; }
.df-screen {
  position: relative;
  aspect-ratio: 16 / 9;
  border-radius: 10px;
  overflow: hidden;
  background: radial-gradient(ellipse at 50% 42%, #2b3546 0%, #161c26 75%);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.12), 0 10px 28px rgba(0, 0, 0, 0.14);
}
.df-screen img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.df-screen img + .df-play { box-shadow: 0 0 0 10px rgba(255, 255, 255, 0.25); }
.df-play {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 84px;
  height: 84px;
  border-radius: 50%;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
}
.df-play svg { width: 40px; height: 40px; fill: var(--accent); margin-left: 5px; }
.df-bar { position: absolute; left: 18px; right: 18px; bottom: 16px; height: 4px; border-radius: 2px; background: rgba(255, 255, 255, 0.28); }
figcaption { margin-top: 14px; font-size: 20px; font-weight: 600; color: var(--ink); text-align: center; }
</style>
