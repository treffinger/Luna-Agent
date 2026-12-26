<script setup>
import { ChevronLeftIcon, ChevronRightIcon } from "@lucide/vue";
import { useI18n } from "vue-i18n";

defineProps({
  label: { type: String, required: true },
  isCurrentWeek: { type: Boolean, required: true },
});
const emit = defineEmits(["previous", "next"]);
const { t } = useI18n();

const BUTTON_CLASS =
  "flex size-11 cursor-pointer items-center justify-center rounded-full bg-surface hover:bg-line focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none disabled:cursor-default disabled:opacity-40 disabled:hover:bg-surface lg:size-9";
</script>

<template>
  <div class="flex items-center gap-2">
    <p aria-live="polite" class="mr-auto font-semibold lg:mr-2">{{ label }}</p>
    <button type="button" :aria-label="t('activities.calendar.previousWeek')" :disabled="isCurrentWeek"
      @click="emit('previous')" :class="BUTTON_CLASS">
      <ChevronLeftIcon class="size-5" />
    </button>
    <button type="button" :aria-label="t('activities.calendar.nextWeek')" @click="emit('next')" :class="BUTTON_CLASS">
      <ChevronRightIcon class="size-5" />
    </button>
  </div>
</template>
