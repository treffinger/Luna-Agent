<script setup>
import { useI18n } from "vue-i18n";

import ActivityIndicator from "./ActivityIndicator.vue";
import MaskIcon from "./MaskIcon.vue";
import settingsIcon from "../assets/settings.svg";
import LunaAvatar from "../avatar/LunaAvatar.vue";
import { AGENT_NAME } from "../config.js";

defineProps({
  activeTasks: { type: Number, required: true },
  mood: { type: String, required: true },
});
defineEmits(["open-settings"]);
const { t } = useI18n();
</script>

<template>
  <header
    class="pointer-events-none absolute inset-x-0 top-0 z-10 flex flex-col items-center gap-1 pt-[max(env(safe-area-inset-top),0.75rem)]">
    <LunaAvatar :mood="mood" class="w-20 md:w-36 roomy:w-44" />
    <h1 class="sr-only font-display text-lg leading-tight font-bold md:not-sr-only">{{ AGENT_NAME }}</h1>
    <ActivityIndicator :count="activeTasks" />
    <button type="button" :aria-label="t('settings.open')" :title="t('settings.open')" @click="$emit('open-settings')"
      class="pointer-events-auto absolute top-[max(env(safe-area-inset-top),0.75rem)] right-3 flex size-11 cursor-pointer items-center justify-center rounded-full text-muted hover:bg-surface focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none md:right-6">
      <MaskIcon :src="settingsIcon" class="size-5" />
    </button>
  </header>
</template>
