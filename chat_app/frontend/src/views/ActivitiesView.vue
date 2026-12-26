<script setup>
import { ref } from "vue";
import { useI18n } from "vue-i18n";

import ActivityTabs from "../components/ActivityTabs.vue";

const TABS = ["active", "scheduled", "list"];
const PANEL_ID = "activities-panel";

const { t } = useI18n();
const tab = ref(TABS[0]);
</script>

<template>
  <section class="absolute inset-0 flex flex-col">
    <header
      class="shrink-0 border-b border-line pt-[max(env(safe-area-inset-top),0.75rem)] md:border-0 md:pt-[calc(max(env(safe-area-inset-top),0.75rem)+4rem)]">
      <div class="mx-auto w-full max-w-5xl px-5 md:px-7">
        <h1 class="flex h-11 items-center font-display text-2xl font-bold">{{ t("activities.title") }}</h1>
        <div class="md:border-b md:border-line">
          <ActivityTabs v-model="tab" :tabs="TABS" :panel-id="PANEL_ID" />
        </div>
      </div>
    </header>
    <div :id="PANEL_ID" role="tabpanel" :aria-labelledby="`${PANEL_ID}-${tab}`" tabindex="0"
      class="min-h-0 flex-1 overflow-y-auto overscroll-contain focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none focus-visible:ring-inset" />
  </section>
</template>
