<script setup>
import { useI18n } from "vue-i18n";

import LoadingDots from "./LoadingDots.vue";

defineProps({ action: { type: String, default: null } });
const { t } = useI18n();
</script>

<template>
  <p v-if="action"
    class="flex w-fit items-center gap-2 rounded-full bg-panel px-3 py-1.5 text-sm text-muted shadow-sm">
    <LoadingDots />
    <span>{{ t(`status.${action}`) }}</span>
  </p>
</template>
