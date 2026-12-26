<script setup>
import { Maximize2Icon, XIcon } from "@lucide/vue";
import { computed, onDeactivated, useTemplateRef } from "vue";
import { useI18n } from "vue-i18n";

import PreviewMessage from "./PreviewMessage.vue";
import PreviewWindow from "./PreviewWindow.vue";
import { getJson } from "../../api/client.js";
import { usePolling } from "../../composables/usePolling.js";

const POLL_INTERVAL_MS = 1_000;

const props = defineProps({
  agentId: { type: String, required: true },
  title: { type: String, required: true },
});
const { t } = useI18n();
const dialog = useTemplateRef("dialog");

const { data: frame, error } = usePolling(async (previous) => {
  const query = previous ? `?after=${previous.sequence}` : "";
  const next = await getJson(`/api/subagents/${props.agentId}/browser${query}`);
  return { ...next, image: next.image ?? previous?.image };
}, POLL_INTERVAL_MS);

const message = computed(() => {
  if (error.value?.status === 404) return t("activities.browser.closed");
  return error.value && !frame.value ? t("activities.unavailable") : null;
});
const visibleFrame = computed(() => (message.value ? null : frame.value));
const address = computed(() => visibleFrame.value?.url.replace(/^https?:\/\//, "") ?? "");
const imageUrl = computed(() => (visibleFrame.value ? `data:image/jpeg;base64,${visibleFrame.value.image}` : null));

onDeactivated(() => dialog.value.close());
</script>

<template>
  <PreviewWindow>
    <template #bar>
      <p class="min-w-0 flex-1 truncate rounded-md bg-panel px-2 py-0.5">{{ address || "\u00a0" }}</p>
      <button v-if="imageUrl" type="button" :aria-label="t('activities.browser.enlarge')"
        :title="t('activities.browser.enlarge')" @click="dialog.showModal()"
        class="-mr-1.5 hidden size-8 shrink-0 cursor-pointer items-center justify-center rounded-full hover:bg-line focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none md:flex">
        <Maximize2Icon class="size-4" />
      </button>
    </template>
    <img v-if="imageUrl" :src="imageUrl" :alt="t('activities.browser.image')" class="size-full object-contain">
    <PreviewMessage v-else :text="message" />
  </PreviewWindow>

  <dialog ref="dialog" :aria-label="title || t('activities.views.browser')" @click.self="dialog.close()"
    class="m-auto w-[min(80rem,calc(100vw-4rem),calc((100dvh-8rem)*16/9))] max-w-none overflow-hidden rounded-2xl border border-line bg-panel text-ink shadow-2xl backdrop:bg-black/60">
    <div class="flex h-14 items-center gap-4 pr-2 pl-5">
      <h2 class="shrink-0 font-semibold empty:hidden">{{ title }}</h2>
      <p class="min-w-0 flex-1 truncate text-sm text-muted">{{ address }}</p>
      <button type="button" :aria-label="t('activities.browser.close')" :title="t('activities.browser.close')"
        @click="dialog.close()"
        class="flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full text-muted hover:bg-surface focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none">
        <XIcon class="size-5" />
      </button>
    </div>
    <div class="relative aspect-video border-t border-line">
      <img v-if="imageUrl" :src="imageUrl" :alt="t('activities.browser.image')" class="size-full object-contain">
      <PreviewMessage v-else :text="message" />
    </div>
  </dialog>
</template>
