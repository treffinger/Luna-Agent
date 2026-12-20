<script setup>
import { onBeforeUnmount, onMounted, useTemplateRef, watch } from "vue";

import { AvatarAnimator } from "./AvatarAnimator.js";
import { MOODS } from "./moods.js";
import source from "./luna.svg?raw";

const props = defineProps({
  mood: { type: String, default: "neutral", validator: (mood) => mood in MOODS },
});

const root = useTemplateRef("root");
let animator;

onMounted(() => (animator = new AvatarAnimator(root.value.querySelector("svg"), props.mood)));
onBeforeUnmount(() => animator.destroy());
watch(
  () => props.mood,
  (mood) => animator?.setMood(mood),
);
</script>

<template>
  <div ref="root" aria-hidden="true" class="*:block *:w-full *:overflow-visible" v-html="source" />
</template>
