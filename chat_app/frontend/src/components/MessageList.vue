<script setup>
import { computed, onBeforeUnmount, onMounted, useTemplateRef, watch } from "vue";

import DaySeparator from "./DaySeparator.vue";
import MessageBubble from "./MessageBubble.vue";
import StatusLine from "./StatusLine.vue";

const END_THRESHOLD = 40;

const props = defineProps({
  messages: { type: Array, required: true },
  status: { type: String, default: null },
});

const emit = defineEmits(["answered"]);

const scroller = useTemplateRef("scroller");
const content = useTemplateRef("content");
let atEnd = true;

const reactedCount = computed(() => props.messages.filter((message) => message.reactions).length);

const items = computed(() =>
  props.messages.flatMap((message, index) => {
    const startsDay = index === 0 || props.messages[index - 1].day !== message.day;
    const bubble = { key: message.id, message };
    return startsDay ? [{ key: `day-${message.day}`, day: message.day }, bubble] : [bubble];
  }),
);

function scrollToEnd() {
  scroller.value.scrollTop = scroller.value.scrollHeight;
}

function trackEnd() {
  const { scrollHeight, scrollTop, clientHeight } = scroller.value;
  atEnd = scrollHeight - scrollTop - clientHeight < END_THRESHOLD;
}

const observer = new ResizeObserver(() => {
  if (atEnd) scrollToEnd();
});

onMounted(() => {
  observer.observe(scroller.value);
  observer.observe(content.value);
});
onBeforeUnmount(() => observer.disconnect());

watch([() => props.messages.length, reactedCount], scrollToEnd, { flush: "post" });
</script>

<template>
  <div ref="scroller" class="mask-fade-edges relative flex-1 overflow-y-auto overscroll-contain" @scroll="trackEnd">
    <div ref="content" aria-live="polite"
      class="mx-auto flex min-h-full max-w-3xl flex-col justify-end gap-2 px-3.5 pt-39 pb-[calc(var(--composer-height)+0.5rem)] md:px-6 md:pt-61 roomy:pt-69">
      <template v-for="item in items" :key="item.key">
        <DaySeparator v-if="item.day" :day="item.day" />
        <MessageBubble v-else :message="item.message" @answered="emit('answered', $event)" />
      </template>
      <slot />
      <StatusLine :action="status" />
    </div>
  </div>
</template>
