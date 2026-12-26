<script setup>
import { useI18n } from "vue-i18n";

import LoadingDots from "../LoadingDots.vue";

defineProps({ failed: { type: Boolean, required: true } });
const emit = defineEmits(["retry"]);
const { t } = useI18n();
</script>

<template>
  <div class="flex flex-col items-center gap-4 py-16 text-center">
    <template v-if="failed">
      <p role="alert" class="text-muted">{{ t("activities.loadFailed") }}</p>
      <button type="button" @click="emit('retry')"
        class="h-11 cursor-pointer rounded-full bg-surface px-5 font-semibold hover:bg-line focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none">
        {{ t("activities.retry") }}
      </button>
    </template>
    <LoadingDots v-else />
  </div>
</template>
