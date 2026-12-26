<script setup>
import { ChevronDownIcon } from "@lucide/vue";
import { computed, ref, useId } from "vue";
import { useI18n } from "vue-i18n";

import BrowserPreview from "./BrowserPreview.vue";
import PreviewMessage from "./PreviewMessage.vue";
import TerminalPreview from "./TerminalPreview.vue";

const VIEWS = ["browser", "terminal"];

const props = defineProps({
  subagent: { type: Object, required: true },
  initiallyExpanded: { type: Boolean, required: true },
});
const { t } = useI18n();
const contentId = useId();

const expanded = ref(props.initiallyExpanded);
const chosenView = ref(null);
const view = computed(() => chosenView.value ?? props.subagent.views[0]);
</script>

<template>
  <li class="rounded-2xl border border-line bg-panel shadow-sm">
    <h2>
      <button type="button" :aria-expanded="expanded" :aria-controls="contentId" @click="expanded = !expanded"
        class="flex min-h-14 w-full cursor-pointer items-center justify-between gap-4 rounded-2xl px-4 py-3 text-left font-semibold focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none md:px-5">
        <span class="min-w-0 wrap-anywhere">{{ subagent.user_facing_title }}</span>
        <ChevronDownIcon class="size-5 shrink-0 text-muted transition-transform" :class="{ 'rotate-180': expanded }" />
      </button>
    </h2>
    <div v-if="expanded" :id="contentId" class="flex flex-col gap-3 px-3 pb-3 md:px-5 md:pb-5">
      <div role="group" :aria-label="t('activities.views.label')" class="flex rounded-full bg-surface p-1 md:w-fit">
        <button v-for="option in VIEWS" :key="option" type="button" :aria-pressed="view === option"
          :disabled="!subagent.views.includes(option)" @click="chosenView = option"
          class="h-10 flex-1 cursor-pointer rounded-full px-4 text-sm font-semibold text-muted transition-colors hover:text-ink focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none disabled:cursor-default disabled:text-muted disabled:opacity-50 aria-pressed:bg-panel aria-pressed:text-ink aria-pressed:shadow-md md:h-9 dark:aria-pressed:bg-line">
          {{ t(`activities.views.${option}`) }}
        </button>
      </div>
      <BrowserPreview v-if="view === 'browser'" :agent-id="subagent.agent_id" :title="subagent.user_facing_title" />
      <TerminalPreview v-else-if="view === 'terminal'" :agent-id="subagent.agent_id" />
      <div v-else class="relative aspect-video rounded-xl bg-surface">
        <PreviewMessage />
      </div>
    </div>
  </li>
</template>
