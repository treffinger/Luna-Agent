<script setup>
import { computed } from "vue";
import { useI18n } from "vue-i18n";

import ChoicePrompt from "./ChoicePrompt.vue";
import FileLabel from "./FileLabel.vue";
import checkDelivered from "../assets/check-delivered.svg";
import checkRead from "../assets/check-read.svg";
import { renderMarkdown } from "../lib/markdown.js";

const props = defineProps({ message: { type: Object, required: true } });
const emit = defineEmits(["answered"]);
const { t } = useI18n();

const STYLES = {
  user: {
    bubble: "origin-bottom-right self-end rounded-br-md bg-accent text-white shadow-md",
    file: "bg-black/15 hover:bg-black/25",
    time: "text-white/80",
  },
  assistant: {
    bubble: "origin-bottom-left self-start rounded-bl-md border border-ink/10 bg-surface shadow-md",
    file: "bg-ink/5 hover:bg-ink/10",
    time: "text-muted",
  },
};

const style = computed(() => STYLES[props.message.role]);
const isUser = computed(() => props.message.role === "user");
const html = computed(() => (isUser.value ? "" : renderMarkdown(props.message.content)));
const receipt = computed(() =>
  props.message.read
    ? { icon: checkRead, label: t("receipt.read") }
    : { icon: checkDelivered, label: t("receipt.delivered") },
);
</script>

<template>
  <div :data-id="message.id"
    class="relative max-w-[85%] rounded-[1.25rem] px-3.5 py-2.5 wrap-anywhere md:max-w-[35rem]"
    :class="[style.bubble, message.fresh && 'motion-safe:animate-message-in', message.reactions && 'mb-4']">
    <a v-for="file in message.attachments" :key="file.id" :href="`/files/${file.id}/${encodeURIComponent(file.name)}`"
      :download="file.name" class="mb-1.5 block rounded-xl px-3 py-2 underline" :class="style.file">
      <FileLabel :name="file.name" />
    </a>
    <span v-if="isUser" class="whitespace-pre-wrap">{{ message.content }}</span>
    <div v-else class="markdown" v-html="html" />
    <time class="ml-2 inline-block text-[0.7rem]" :class="style.time">{{ message.time }}</time>
    <ChoicePrompt v-if="message.choice" :message="message" @answered="emit('answered', $event)" />
    <img v-if="isUser" :src="receipt.icon" :alt="receipt.label" :title="receipt.label"
      class="ml-1 inline-block h-3.5 w-auto align-[-2px]">
    <span v-if="message.reactions"
      class="absolute -bottom-4 left-3 rounded-full border border-line bg-panel px-2 py-0.5 text-lg leading-6 shadow-sm">{{
        message.reactions }}</span>
  </div>
</template>
