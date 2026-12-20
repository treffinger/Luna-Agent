<script setup>
import { computed } from "vue";

const props = defineProps({ src: { type: String, required: true } });

const style = computed(() => {
  const mask = `url("${props.src}") center / contain no-repeat`;
  return { mask, WebkitMask: mask };
});
</script>

<template>
  <span class="inline-block bg-current" :style="style" aria-hidden="true" />
</template>
