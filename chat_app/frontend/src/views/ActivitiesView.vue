<script setup>
import { ref, useTemplateRef, watch } from "vue";
import { useI18n } from "vue-i18n";

import ActiveSubagents from "../components/activities/ActiveSubagents.vue";
import ActivityTabs from "../components/activities/ActivityTabs.vue";
import ScheduledList from "../components/activities/ScheduledList.vue";
import SubagentCalendar from "../components/activities/SubagentCalendar.vue";

const TABS = ["active", "scheduled", "list"];
const PANEL_ID = "activities-panel";
const TOOLBAR_ID = "activities-toolbar";

defineProps({ subagents: { type: Array, required: true } });
const { t } = useI18n();
const tab = ref(TABS[0]);
const panel = useTemplateRef("panel");

watch(tab, () => (panel.value.scrollTop = 0));
</script>

<template>
  <section class="absolute inset-0 flex flex-col">
    <header
      class="shrink-0 border-b border-line pt-[max(env(safe-area-inset-top),0.75rem)] md:border-0 md:pt-[calc(max(env(safe-area-inset-top),0.75rem)+4rem)]">
      <div class="mx-auto w-full max-w-5xl px-5 md:px-7">
        <h1 class="flex h-11 items-center font-display text-2xl font-bold">{{ t("activities.title") }}</h1>
        <div class="flex items-center justify-between md:border-b md:border-line">
          <ActivityTabs v-model="tab" :tabs="TABS" :panel-id="PANEL_ID" />
          <div :id="TOOLBAR_ID" />
        </div>
      </div>
    </header>
    <div :id="PANEL_ID" ref="panel" role="tabpanel" :aria-labelledby="`${PANEL_ID}-${tab}`" tabindex="0"
      class="min-h-0 flex-1 overflow-y-auto overscroll-contain focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none focus-visible:ring-inset">
      <div class="mx-auto w-full max-w-5xl px-4 py-4 md:px-7 md:py-6">
        <KeepAlive>
          <ActiveSubagents v-if="tab === 'active'" :subagents="subagents" />
          <SubagentCalendar v-else-if="tab === 'scheduled'" :toolbar="`#${TOOLBAR_ID}`" />
          <ScheduledList v-else />
        </KeepAlive>
      </div>
    </div>
  </section>
</template>
