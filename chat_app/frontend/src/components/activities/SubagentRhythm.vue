<script setup>
import { RepeatIcon } from "@lucide/vue";

import { useScheduleTexts } from "../../composables/useScheduleTexts.js";

defineProps({ cron: { type: String, default: null } });
const { rhythmText } = useScheduleTexts();
</script>

<template>
  <p class="flex items-center gap-2 text-sm text-muted">
    <RepeatIcon v-if="cron" class="size-3.5 shrink-0" aria-hidden="true" />
    {{ rhythmText(cron) }}
  </p>
</template>
