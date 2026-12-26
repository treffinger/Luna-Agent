<script setup>
import { computed, onActivated, onDeactivated, ref, watch } from "vue";
import { useI18n } from "vue-i18n";

import CalendarDayList from "./CalendarDayList.vue";
import CalendarWeekGrid from "./CalendarWeekGrid.vue";
import LoadState from "./LoadState.vue";
import WeekNavigation from "./WeekNavigation.vue";
import { getJson } from "../../api/client.js";
import { useMediaQuery } from "../../composables/useMediaQuery.js";
import { usePolling } from "../../composables/usePolling.js";
import { addDays, dayOf, deviceDay, formatDayRange, startOfWeek, weekFrom } from "../../lib/calendar.js";

const POLL_INTERVAL_MS = 30_000;

defineProps({ toolbar: { type: String, required: true } });
const { locale } = useI18n();
const isWide = useMediaQuery("(width >= 64rem)");

const isActive = ref(true);
onActivated(() => (isActive.value = true));
onDeactivated(() => (isActive.value = false));

const today = ref(deviceDay());
const weekOffset = ref(0);
const firstDay = computed(() => addDays(startOfWeek(today.value), weekOffset.value * 7));
const label = computed(() =>
  formatDayRange(firstDay.value, addDays(firstDay.value, 6), locale.value, { day: "numeric", month: "long" }),
);

const { data: calendar, error, refresh } = usePolling(async () => {
  const from = firstDay.value;
  const { now, entries } = await getJson(`/api/subagents/calendar?from=${from}`);
  today.value = dayOf(now);
  return { from, now, entries };
}, POLL_INTERVAL_MS);
watch(firstDay, refresh);

const isLoaded = computed(() => calendar.value?.from === firstDay.value);

const days = computed(() => {
  const now = Date.parse(calendar.value.now);
  const isPast = (entry) =>
    entry.multiple_runs ? dayOf(entry.starts_at) < today.value : Date.parse(entry.starts_at) < now;
  const next = calendar.value.entries.find((entry) => !entry.multiple_runs && !isPast(entry));

  return weekFrom(firstDay.value).map((day) => ({
    day,
    isToday: day === today.value,
    entries: calendar.value.entries
      .filter((entry) => dayOf(entry.starts_at) === day)
      .map((entry) => ({ ...entry, isPast: isPast(entry), isNext: weekOffset.value === 0 && entry === next }))
      .sort((a, b) => b.multiple_runs - a.multiple_runs),
  }));
});
</script>

<template>
  <div>
    <Teleport v-if="isActive" defer :to="toolbar" :disabled="!isWide">
      <WeekNavigation :label="label" :is-current-week="weekOffset === 0" @previous="weekOffset -= 1"
        @next="weekOffset += 1" />
    </Teleport>
    <LoadState v-if="!isLoaded" :failed="Boolean(error)" @retry="refresh" />
    <CalendarWeekGrid v-else-if="isWide" :days="days" />
    <CalendarDayList v-else :days="days" class="mt-3" />
  </div>
</template>
