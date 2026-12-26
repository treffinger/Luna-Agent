<script setup>
import LoadingDots from "../LoadingDots.vue";

defineProps({ text: { type: String, default: null } });
</script>

<template>
  <div class="absolute inset-0 flex items-center justify-center p-4 text-center text-sm opacity-70">
    <p v-if="text">{{ text }}</p>
    <LoadingDots v-else />
  </div>
</template>
