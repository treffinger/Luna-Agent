<script setup>
import { computed, onBeforeUnmount, onMounted, ref, useTemplateRef } from "vue";

import ChatHeader from "../components/ChatHeader.vue";
import Composer from "../components/Composer.vue";
import MessageList from "../components/MessageList.vue";
import PixelBackground from "../components/PixelBackground.vue";
import SettingsPanel from "../components/SettingsPanel.vue";
import StartSuggestions from "../components/StartSuggestions.vue";
import { useAvatarMood } from "../composables/useAvatarMood.js";
import { useChat } from "../composables/useChat.js";
import { useEventStream } from "../composables/useEventStream.js";
import { useMcpServers } from "../composables/useMcpServers.js";
import { useNotifications } from "../composables/useNotifications.js";
import { usePresence } from "../composables/usePresence.js";
import { useSession } from "../composables/useSession.js";
import { useUpdate } from "../composables/useUpdate.js";

const { logout } = useSession();
const {
  handlers: chatHandlers,
  messages,
  status,
  activeTasks,
  busySubagents,
  isCallActive,
  addUserMessage,
  markAnswered,
} = useChat();
const { handlers: mcpHandlers } = useMcpServers();
const { hasUserMessage } = useEventStream({ ...chatHandlers, ...mcpHandlers });
const showSuggestions = computed(
  () => hasUserMessage.value === false && !messages.some((message) => message.role === "user"),
);
const mood = useAvatarMood({ messages, status, busySubagents, isCallActive });
const { refresh: refreshNotifications } = useNotifications();
const { update, check: checkForUpdate } = useUpdate();
const settingsOpen = ref(false);

const composer = useTemplateRef("composer");
const composerHeight = ref(0);
const composerObserver = new ResizeObserver(([entry]) => {
  composerHeight.value = entry.borderBoxSize[0].blockSize;
});

usePresence();
onMounted(refreshNotifications);
onMounted(checkForUpdate);
onMounted(() => composerObserver.observe(composer.value.$el));
onBeforeUnmount(() => composerObserver.disconnect());
</script>

<template>
  <main class="relative flex min-h-0 flex-1 flex-col" :style="{ '--composer-height': `${composerHeight}px` }">
    <div class="background-full pointer-events-none dark:bg-linear-to-b dark:from-canvas dark:to-[#121a3a]">
      <PixelBackground class="mask-behind-chat size-full" />
    </div>
    <ChatHeader :active-tasks="activeTasks" :mood="mood" :update-available="update.available"
      @open-settings="settingsOpen = true" />
    <MessageList :messages="messages" :status="status" @answered="markAnswered">
      <StartSuggestions v-if="showSuggestions" @sent="addUserMessage" />
    </MessageList>
    <Composer ref="composer" @sent="addUserMessage" />
    <SettingsPanel v-if="settingsOpen" @close="settingsOpen = false" @logout="logout" />
  </main>
</template>
