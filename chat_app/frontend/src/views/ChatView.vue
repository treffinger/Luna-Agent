<script setup>
import { computed, onBeforeUnmount, onMounted, ref, useTemplateRef } from "vue";

import ChatHeader from "../components/ChatHeader.vue";
import Composer from "../components/Composer.vue";
import MessageList from "../components/MessageList.vue";
import PixelBackground from "../components/PixelBackground.vue";
import StartSuggestions from "../components/StartSuggestions.vue";

const props = defineProps({
  messages: { type: Array, required: true },
  status: { type: String, default: null },
  mood: { type: String, required: true },
  hasUserMessage: { type: Boolean, default: null },
});
const emit = defineEmits(["sent", "answered"]);

const showSuggestions = computed(
  () => props.hasUserMessage === false && !props.messages.some((message) => message.role === "user"),
);

const composer = useTemplateRef("composer");
const composerHeight = ref(0);
const composerObserver = new ResizeObserver(([entry]) => {
  composerHeight.value = entry.borderBoxSize[0].blockSize;
});

onMounted(() => composerObserver.observe(composer.value.$el));
onBeforeUnmount(() => composerObserver.disconnect());
</script>

<template>
  <section class="absolute inset-0 flex flex-col" :style="{ '--composer-height': `${composerHeight}px` }">
    <div class="background-full pointer-events-none dark:bg-linear-to-b dark:from-canvas dark:to-[#121a3a]">
      <PixelBackground class="mask-behind-chat size-full" />
    </div>
    <ChatHeader :mood="mood" />
    <MessageList :messages="messages" :status="status" @answered="emit('answered', $event)">
      <StartSuggestions v-if="showSuggestions" @sent="emit('sent', $event)" />
    </MessageList>
    <Composer ref="composer" @sent="emit('sent', $event)" />
  </section>
</template>
