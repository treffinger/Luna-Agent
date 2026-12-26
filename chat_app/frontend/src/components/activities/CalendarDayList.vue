<script setup>
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import SubagentRhythm from "./SubagentRhythm.vue";
import { useScheduleTexts } from "../../composables/useScheduleTexts.js";
import { formatDay } from "../../lib/calendar.js";

const MAX_MARKERS = 4;

const props = defineProps({ days: { type: Array, required: true } });
const { t, locale } = useI18n();
const { timeText } = useScheduleTexts();

const chosenDay = ref(null);
const selected = computed(
  () =>
    props.days.find(({ day }) => day === chosenDay.value) ?? props.days.find(({ isToday }) => isToday) ?? props.days[0],
);
const heading = computed(() => {
  const { day, isToday } = selected.value;
  const date = formatDay(day, locale.value, { weekday: "long", day: "numeric", month: "long" });
  return isToday ? t("activities.calendar.today", { date }) : date;
});
</script>

<template>
  <div>
    <ul class="flex rounded-2xl border border-line bg-panel p-1.5">
      <li v-for="{ day, isToday, entries } in days" :key="day" class="flex-1">
        <button type="button" :aria-pressed="day === selected.day" :aria-current="isToday ? 'date' : undefined"
          @click="chosenDay = day"
          class="flex w-full cursor-pointer flex-col items-center gap-1.5 rounded-xl py-2 focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none aria-pressed:bg-accent/12">
          <span class="text-xs text-muted">{{ formatDay(day, locale, { weekday: "short" }) }}</span>
          <span class="flex size-8 items-center justify-center rounded-lg font-semibold"
            :class="{ 'bg-ink text-canvas': isToday }">{{ Number(day.slice(8)) }}</span>
          <span class="flex h-2 gap-0.5" aria-hidden="true">
            <span v-for="entry in entries.slice(0, MAX_MARKERS)" :key="`${entry.agent_id}-${entry.starts_at}`"
              class="size-2 bg-muted" :class="{ 'opacity-40': entry.isPast }" />
          </span>
          <span class="sr-only">{{ t("activities.calendar.count", entries.length) }}</span>
        </button>
      </li>
    </ul>

    <h2 class="mt-6 mb-3 font-semibold">{{ heading }}</h2>
    <ul v-if="selected.entries.length" class="flex flex-col gap-2.5">
      <li v-for="entry in selected.entries" :key="`${entry.agent_id}-${entry.starts_at}`"
        class="flex items-center justify-between gap-4 rounded-2xl border bg-panel px-4 py-3 shadow-sm"
        :class="entry.isNext ? 'border-accent' : 'border-line'">
        <div class="min-w-0">
          <h3 class="font-semibold wrap-anywhere" :class="{ 'text-muted': entry.isPast }">{{ entry.user_facing_title }}</h3>
          <SubagentRhythm :cron="entry.cron" />
        </div>
        <p v-if="!entry.multiple_runs" class="shrink-0 text-sm font-semibold" :class="{ 'text-muted': entry.isPast }">
          {{ timeText(entry.starts_at) }}
        </p>
        <p v-if="entry.isNext" class="sr-only">{{ t("activities.calendar.next") }}</p>
      </li>
    </ul>
    <p v-else class="text-muted">{{ t("activities.calendar.empty") }}</p>
  </div>
</template>
