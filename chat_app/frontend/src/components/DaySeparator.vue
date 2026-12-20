<script setup>
import { computed } from "vue";
import { useI18n } from "vue-i18n";

const props = defineProps({ day: { type: String, required: true } });
const { locale } = useI18n();

const MS_PER_DAY = 86_400_000;

const label = computed(() => {
  const [year, month, date] = props.day.split(".").map(Number);
  const day = new Date(year, month - 1, date);
  const today = new Date();
  today.setHours(0, 0, 0, 0);

  const offset = Math.round((day - today) / MS_PER_DAY);
  if (offset === 0 || offset === -1) {
    return new Intl.RelativeTimeFormat(locale.value, { numeric: "auto" }).format(offset, "day");
  }
  return new Intl.DateTimeFormat(locale.value, {
    weekday: "short",
    day: "numeric",
    month: "long",
    year: year === today.getFullYear() ? undefined : "numeric",
  }).format(day);
});
</script>

<template>
  <p class="my-1 w-fit self-center rounded-full bg-panel px-3 py-1 text-xs text-muted shadow-sm first-letter:uppercase">
    {{ label }}
  </p>
</template>
