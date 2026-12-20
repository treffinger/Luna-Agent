<script setup>
import { useI18n } from "vue-i18n";

defineProps({ count: { type: Number, required: true } });
const { t } = useI18n();
</script>

<template>
  <p role="status" class="flex items-center gap-2 text-sm text-muted empty:hidden">
    <template v-if="count">
      <span class="size-2 rounded-full bg-accent" />
      <span>{{ t("activity.tasks", count) }}</span>
    </template>
  </p>
</template>
