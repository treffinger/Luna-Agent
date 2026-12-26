<script setup>
import { MoonIcon, RepeatIcon, SunIcon, SunriseIcon } from "@lucide/vue";
import { computed } from "vue";
import { useI18n } from "vue-i18n";

import { useScheduleTexts } from "../../composables/useScheduleTexts.js";
import { formatDay } from "../../lib/calendar.js";

const NOON = 12;
const EVENING = 18;
const PERIOD_ICONS = { morning: SunriseIcon, afternoon: SunIcon, evening: MoonIcon };

const props = defineProps({ days: { type: Array, required: true } });
const { t, locale } = useI18n();
const { rhythmText } = useScheduleTexts();

function periodOf({ multiple_runs: multipleRuns, starts_at: startsAt }) {
  if (multipleRuns) return "several";
  const hour = Number(startsAt.slice(11, 13));
  if (hour < NOON) return "morning";
  return hour < EVENING ? "afternoon" : "evening";
}

const periods = computed(() => {
  const hasSeveral = props.days.some(({ entries }) => entries.some((entry) => entry.multiple_runs));
  return [...(hasSeveral ? ["several"] : []), "morning", "afternoon", "evening"].map((id) => ({
    id,
    cells: props.days.map((day) => ({ ...day, entries: day.entries.filter((entry) => periodOf(entry) === id) })),
  }));
});

const clockTime = (timestamp) => `${Number(timestamp.slice(11, 13))}:${timestamp.slice(14, 16)}`;

function entryClass({ isPast, isNext }) {
  if (isPast) return "border-transparent text-muted";
  return isNext ? "border-accent bg-accent/10" : "border-line bg-panel";
}
</script>

<template>
  <div class="overflow-hidden rounded-2xl border border-line bg-panel shadow-sm">
    <table class="w-full table-fixed border-collapse text-left">
      <thead>
        <tr class="border-b border-line">
          <td class="w-36" />
          <th v-for="{ day, isToday } in days" :key="day" scope="col" :aria-current="isToday ? 'date' : undefined"
            class="px-3 py-2 font-normal">
            <span class="flex items-center gap-2">
              <span class="text-sm text-muted">{{ formatDay(day, locale, { weekday: "short" }) }}</span>
              <span class="flex size-7 items-center justify-center rounded-lg font-semibold"
                :class="{ 'bg-ink text-canvas': isToday }">{{ Number(day.slice(8)) }}</span>
            </span>
          </th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="{ id, cells } in periods" :key="id" class="h-24 border-line not-last:border-b">
          <th scope="row" class="px-4 py-3 align-top text-sm font-normal text-muted">
            <span class="flex items-center gap-2">
              <component :is="PERIOD_ICONS[id]" v-if="PERIOD_ICONS[id]" class="size-4 shrink-0" aria-hidden="true" />
              {{ t(`activities.calendar.${id}`) }}
            </span>
          </th>
          <td v-for="{ day, isToday, entries } in cells" :key="day" class="p-1.5 align-top"
            :class="{ 'bg-surface/60': isToday }">
            <ul class="flex flex-col gap-1.5">
              <li v-for="entry in entries" :key="`${entry.agent_id}-${entry.starts_at}`" :title="rhythmText(entry.cron)"
                class="rounded-lg border px-2 py-1.5 text-xs" :class="entryClass(entry)">
                <p class="flex items-center justify-between gap-1">
                  <span class="truncate">{{ entry.multiple_runs ? rhythmText(entry.cron) : clockTime(entry.starts_at) }}</span>
                  <RepeatIcon v-if="entry.cron" class="size-3 shrink-0" aria-hidden="true" />
                </p>
                <p class="mt-0.5 text-sm leading-tight font-semibold wrap-break-word hyphens-auto">{{ entry.user_facing_title }}</p>
                <p v-if="entry.isNext" class="sr-only">{{ t("activities.calendar.next") }}</p>
              </li>
            </ul>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
