<script setup>
import { useI18n } from "vue-i18n";

defineProps({ action: { type: String, default: null } });
const { t } = useI18n();
</script>

<template>
  <p v-if="action"
    class="flex w-fit items-center gap-2 rounded-full bg-panel px-3 py-1.5 text-sm text-muted shadow-sm">
    <span class="flex gap-1" aria-hidden="true">
      <span class="size-1.5 rounded-full bg-muted motion-safe:animate-bounce" />
      <span class="size-1.5 rounded-full bg-muted motion-safe:animate-bounce motion-safe:[animation-delay:150ms]" />
      <span class="size-1.5 rounded-full bg-muted motion-safe:animate-bounce motion-safe:[animation-delay:300ms]" />
    </span>
    <span>{{ t(`status.${action}`) }}</span>
  </p>
</template>
