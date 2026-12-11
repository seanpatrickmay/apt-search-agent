<!-- Footer on every slide except the cover and the rubric dividers. -->
<template>
  <div v-if="!['cover', 'rubric'].includes($frontmatter.layout)" class="deck-footer">
    <span>Apartment Search Agent · CS4973 Team U3</span>
    <span>{{ $page }} / {{ $nav.total }}</span>
  </div>
</template>
