<script setup>
import { SettingsIcon } from "@lucide/vue";
import { computed } from "vue";
import { useI18n } from "vue-i18n";

import ActivityIndicator from "./ActivityIndicator.vue";
import LunaAvatar from "../avatar/LunaAvatar.vue";
import { AGENT_NAME } from "../config.js";

const props = defineProps({
  activeTasks: { type: Number, required: true },
  mood: { type: String, required: true },
  updateAvailable: { type: Boolean, required: true },
});
defineEmits(["open-settings"]);
const { t } = useI18n();
const settingsLabel = computed(() => t(props.updateAvailable ? "settings.openWithUpdate" : "settings.open"));
</script>

<template>
  <header
    class="pointer-events-none absolute inset-x-0 top-0 z-10 flex flex-col items-center gap-1 pt-[max(env(safe-area-inset-top),0.75rem)]">
    <LunaAvatar :mood="mood" class="w-20 md:w-36 roomy:w-44" />
    <h1 class="sr-only font-display text-lg leading-tight font-bold md:not-sr-only">{{ AGENT_NAME }}</h1>
    <ActivityIndicator :count="activeTasks" />
    <button type="button" :aria-label="settingsLabel" :title="settingsLabel" @click="$emit('open-settings')"
      class="pointer-events-auto absolute top-[max(env(safe-area-inset-top),0.75rem)] right-3 flex size-11 cursor-pointer items-center justify-center rounded-full text-muted hover:bg-surface focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none md:right-6">
      <SettingsIcon class="size-5" />
      <span v-if="updateAvailable" aria-hidden="true"
        class="absolute top-2 right-2 size-2.5 rounded-full bg-red-600 ring-2 ring-canvas dark:bg-red-400"></span>
    </button>
  </header>
</template>
