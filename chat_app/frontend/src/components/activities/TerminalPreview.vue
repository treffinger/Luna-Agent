<script setup>
import { computed, useTemplateRef, watch } from "vue";
import { useI18n } from "vue-i18n";

import PreviewMessage from "./PreviewMessage.vue";
import PreviewWindow from "./PreviewWindow.vue";
import { getJson } from "../../api/client.js";
import { usePolling } from "../../composables/usePolling.js";
import { readableOutput } from "../../lib/terminalOutput.js";

const POLL_INTERVAL_MS = 1_000;
const END_THRESHOLD = 24;

const props = defineProps({ agentId: { type: String, required: true } });
const { t } = useI18n();

const { data: terminal, error } = usePolling(
  () => getJson(`/api/subagents/${props.agentId}/terminal`),
  POLL_INTERVAL_MS,
);

const message = computed(() => {
  if (error.value?.status === 404) return t("activities.terminal.closed");
  return error.value && !terminal.value ? t("activities.unavailable") : null;
});
const commands = computed(() =>
  terminal.value.commands.map((command) => ({ ...command, output: readableOutput(command.output) })),
);
const isRunning = computed(() => commands.value.at(-1)?.status === "running");

const scroller = useTemplateRef("scroller");
let atEnd = true;

function trackEnd() {
  const { scrollHeight, scrollTop, clientHeight } = scroller.value;
  atEnd = scrollHeight - scrollTop - clientHeight < END_THRESHOLD;
}

function followEnd() {
  if (scroller.value && atEnd) scroller.value.scrollTop = scroller.value.scrollHeight;
}

watch(terminal, followEnd, { flush: "post" });
</script>

<template>
  <PreviewWindow dark>
    <template #bar>
      <p class="min-w-0 truncate">{{ ["bash", terminal?.working_directory].filter(Boolean).join(" · ") }}</p>
    </template>
    <div v-if="terminal && !message" ref="scroller" @scroll="trackEnd"
      class="absolute inset-0 overflow-y-auto overscroll-contain p-3 font-mono text-xs leading-relaxed *:wrap-anywhere *:whitespace-pre-wrap">
      <template v-for="(command, index) in commands" :key="index">
        <p><span class="text-[#a9a7ba] select-none">$ </span>{{ command.command }}</p>
        <p v-if="command.output" class="text-[#c9c7d6]">{{ command.output }}</p>
        <p v-if="command.status === 'failed'" class="text-red-400">{{ t("activities.terminal.failed") }}</p>
      </template>
      <p aria-hidden="true"><span v-if="!isRunning" class="text-[#a9a7ba]">$ </span><span
          class="inline-block h-[1.2em] w-[0.6em] bg-current align-text-bottom motion-safe:animate-pulse" /></p>
    </div>
    <PreviewMessage v-else :text="message" />
  </PreviewWindow>
</template>
