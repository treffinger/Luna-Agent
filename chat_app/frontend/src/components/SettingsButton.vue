<script setup>
import { SettingsIcon } from "@lucide/vue";
import { computed } from "vue";
import { useI18n } from "vue-i18n";

const props = defineProps({
  updateAvailable: { type: Boolean, required: true },
});
const { t } = useI18n();
const label = computed(() => t(props.updateAvailable ? "settings.openWithUpdate" : "settings.open"));
</script>

<template>
  <button type="button" :aria-label="label" :title="label"
    class="absolute top-[max(env(safe-area-inset-top),0.75rem)] right-3 z-10 flex size-11 cursor-pointer items-center justify-center rounded-full text-muted hover:bg-surface focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none md:right-6">
    <SettingsIcon class="size-5" />
    <span v-if="updateAvailable" aria-hidden="true"
      class="absolute top-2 right-2 size-2.5 rounded-full bg-red-600 ring-2 ring-canvas dark:bg-red-400"></span>
  </button>
</template>
