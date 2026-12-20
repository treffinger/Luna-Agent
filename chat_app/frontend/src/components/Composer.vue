<script setup>
import { nextTick, onMounted, ref, useTemplateRef } from "vue";
import { useI18n } from "vue-i18n";

import FileLabel from "./FileLabel.vue";
import { sendMessage } from "../api/client.js";
import { AGENT_NAME } from "../config.js";
import { useSession } from "../composables/useSession.js";
import { closeKeyboard, openKeyboard } from "../lib/viewport.js";

const emit = defineEmits(["sent"]);
const { t } = useI18n();
const { maxUploadBytes } = useSession();

const input = useTemplateRef("input");
const picker = useTemplateRef("picker");
const text = ref("");
const files = ref([]);
const notice = ref("");
const uploading = ref(false);

const hasKeyboard = window.matchMedia("(pointer: fine)").matches;

function focusInput() {
  if (hasKeyboard) input.value.focus();
}

onMounted(focusInput);

function addFiles() {
  files.value = [...files.value, ...picker.value.files];
  picker.value.value = "";
  notice.value = "";
  focusInput();
}

function removeFile(file) {
  files.value = files.value.filter((other) => other !== file);
  notice.value = "";
}

async function submit() {
  const content = text.value.trim();
  const selected = files.value;
  const withFiles = selected.length > 0;
  if (!content && !withFiles) return;

  const bytes = selected.reduce((sum, file) => sum + file.size, 0);
  if (bytes > maxUploadBytes.value) {
    notice.value = t("chat.tooLarge");
    return;
  }

  if (withFiles) {
    uploading.value = true;
    notice.value = t("chat.uploading");
  } else {
    text.value = "";
    notice.value = "";
  }

  try {
    const { id, timestamp, attachments } = await sendMessage(content, selected);
    emit("sent", { id, timestamp, attachments, content });
    if (withFiles) {
      text.value = "";
      files.value = [];
      notice.value = "";
    }
  } catch (error) {
    text.value ||= content;
    notice.value = t("chat.sendFailed");
    console.error(error);
  } finally {
    if (withFiles) {
      uploading.value = false;
      await nextTick();
      focusInput();
    }
  }
}
</script>

<template>
  <div class="composer-inset absolute inset-x-0 bottom-0 mx-auto w-full max-w-3xl px-3 pt-2 md:px-6 md:pb-6">
    <form @submit.prevent="submit">
      <fieldset :disabled="uploading" class="min-w-0 disabled:opacity-60">
        <ul :aria-label="t('chat.selectedFiles')" class="mb-2 flex flex-wrap gap-2 empty:hidden">
          <li v-for="(file, index) in files" :key="index"
            class="flex max-w-full items-center gap-2 rounded-full border border-ink/15 bg-panel py-1 pr-1 pl-3 text-sm shadow-md">
            <FileLabel :name="file.name" />
            <button type="button" :aria-label="t('chat.removeFile', { name: file.name })" @click="removeFile(file)"
              class="size-7 shrink-0 cursor-pointer rounded-full text-lg leading-none text-muted hover:bg-surface disabled:cursor-default">×</button>
          </li>
        </ul>
        <p role="status" class="mb-2 w-fit rounded-full bg-panel px-3 py-1 text-sm text-muted shadow-sm empty:hidden">{{ notice }}</p>

        <div class="flex items-center gap-2 md:rounded-full md:border md:border-ink/15 md:bg-panel md:p-1.5 md:shadow-xl">
          <input ref="picker" type="file" multiple hidden @change="addFiles">
          <button type="button" :aria-label="t('chat.attach')" @click="picker.click()"
            class="flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full border border-ink/15 bg-panel shadow-lg hover:bg-surface focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none disabled:cursor-default md:border-0 md:bg-surface md:shadow-none">
            <svg class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
              stroke-linecap="round" aria-hidden="true">
              <path d="M12 5v14M5 12h14" />
            </svg>
          </button>
          <input ref="input" v-model="text" autocomplete="off" enterkeyhint="send"
            @touchend="openKeyboard" @blur="closeKeyboard"
            :aria-label="t('chat.inputLabel', { name: AGENT_NAME })"
            :placeholder="t('chat.inputPlaceholder', { name: AGENT_NAME })"
            class="h-12 min-w-0 flex-1 rounded-full border border-ink/15 bg-panel px-5 text-base shadow-lg outline-none placeholder:text-muted focus-visible:ring-2 focus-visible:ring-accent/40 md:h-11 md:border-0 md:px-3 md:shadow-none">
          <button :aria-label="t('chat.send')"
            class="flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full bg-accent text-white shadow-md hover:bg-accent-hover focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:ring-offset-2 focus-visible:outline-none disabled:cursor-default">
            <svg class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
              stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M12 19V5m-7 7 7-7 7 7" />
            </svg>
          </button>
        </div>
      </fieldset>
    </form>
  </div>
</template>
