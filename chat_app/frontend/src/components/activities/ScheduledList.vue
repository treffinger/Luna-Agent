<script setup>
import { useI18n } from "vue-i18n";

import LoadState from "./LoadState.vue";
import SubagentRhythm from "./SubagentRhythm.vue";
import { getJson } from "../../api/client.js";
import { usePolling } from "../../composables/usePolling.js";
import { useScheduleTexts } from "../../composables/useScheduleTexts.js";
import { AGENT_NAME } from "../../config.js";

const POLL_INTERVAL_MS = 30_000;

const { t } = useI18n();
const { dateText } = useScheduleTexts();
const { data: schedule, error, refresh } = usePolling(() => getJson("/api/subagents/scheduled"), POLL_INTERVAL_MS);
</script>

<template>
  <LoadState v-if="!schedule" :failed="Boolean(error)" @retry="refresh" />
  <p v-else-if="!schedule.subagents.length" class="py-16 text-center text-muted">
    {{ t("activities.nothingScheduled", { name: AGENT_NAME }) }}
  </p>
  <div v-else class="md:overflow-hidden md:rounded-2xl md:border md:border-line md:bg-panel md:shadow-sm">
    <div aria-hidden="true"
      class="hidden grid-cols-[minmax(0,1fr)_15rem_15rem] gap-6 border-b border-line px-5 py-3 text-sm text-muted md:grid">
      <span>{{ t("activities.list.task") }}</span>
      <span>{{ t("activities.list.rhythm") }}</span>
      <span>{{ t("activities.list.nextRun") }}</span>
    </div>
    <ul class="divide-y divide-line max-md:border-b max-md:border-line">
      <li v-for="subagent in schedule.subagents" :key="subagent.agent_id"
        class="grid gap-0.5 py-4 first:max-md:pt-1 md:grid-cols-[minmax(0,1fr)_15rem_15rem] md:items-center md:gap-6 md:px-5">
        <h2 class="font-semibold wrap-anywhere">{{ subagent.user_facing_title }}</h2>
        <SubagentRhythm :cron="subagent.cron" class="max-md:order-last" />
        <p class="text-sm md:font-semibold">{{ dateText(subagent.next_run, schedule.now) }}</p>
      </li>
    </ul>
  </div>
</template>
