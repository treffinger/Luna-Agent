<script setup>
import { ref } from "vue";
import { useI18n } from "vue-i18n";

import { sendMessage } from "../api/client.js";
import { pickSuggestions } from "../lib/suggestions.js";

const SUGGESTION_COUNT = 3;

const emit = defineEmits(["sent"]);
const { t } = useI18n();

const suggestions = pickSuggestions(SUGGESTION_COUNT);
const sending = ref(false);
const failed = ref(false);

async function send(suggestion) {
  const content = t(`suggestions.items.${suggestion.id}.prompt`);
  sending.value = true;
  failed.value = false;
  try {
    const { id, timestamp, attachments } = await sendMessage(content, []);
    emit("sent", { id, timestamp, attachments, content });
  } catch (error) {
    failed.value = true;
    console.error(error);
  } finally {
    sending.value = false;
  }
}
</script>

<template>
  <section :aria-label="t('suggestions.label')" class="mt-2 flex flex-col gap-2">
    <ul class="grid gap-2 md:grid-cols-3 md:gap-2.5">
      <li v-for="suggestion in suggestions" :key="suggestion.id">
        <button type="button" :disabled="sending" @click="send(suggestion)"
          class="flex size-full cursor-pointer items-center gap-2.5 rounded-2xl border border-ink/10 bg-panel py-2.5 pr-4 pl-2.5 text-left shadow-md transition-colors hover:border-accent/50 focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none disabled:cursor-default disabled:opacity-60">
          <img :src="suggestion.icon" alt="" class="size-12 shrink-0">
          <span class="min-w-0">
            <span class="block text-sm leading-tight font-semibold">{{
              t(`suggestions.items.${suggestion.id}.title`) }}</span>
            <span class="mt-0.5 block text-xs text-muted">{{
              t(`suggestions.items.${suggestion.id}.description`) }}</span>
          </span>
        </button>
      </li>
    </ul>
    <p v-if="failed" role="alert" class="w-fit rounded-full bg-panel px-3 py-1 text-sm text-muted shadow-sm">{{
      t("chat.sendFailed") }}</p>
  </section>
</template>
