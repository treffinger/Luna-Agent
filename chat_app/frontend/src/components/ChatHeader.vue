<script setup>
import LunaAvatar from "../avatar/LunaAvatar.vue";
import { AGENT_NAME } from "../config.js";

defineProps({
  mood: { type: String, required: true },
});
</script>

<template>
  <header
    class="pointer-events-none absolute inset-x-0 top-0 z-10 flex flex-col items-center gap-1 pt-[max(env(safe-area-inset-top),0.75rem)]">
    <LunaAvatar :mood="mood" class="w-20 md:w-36 roomy:w-44" />
    <h1 class="sr-only font-display text-lg leading-tight font-bold md:not-sr-only">{{ AGENT_NAME }}</h1>
  </header>
</template>
