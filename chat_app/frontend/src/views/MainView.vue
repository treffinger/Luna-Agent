<script setup>
import { onMounted, ref, watch } from "vue";

import ActivitiesView from "./ActivitiesView.vue";
import ChatView from "./ChatView.vue";
import MainNavigation from "../components/MainNavigation.vue";
import SettingsButton from "../components/SettingsButton.vue";
import SettingsPanel from "../components/SettingsPanel.vue";
import { useAvatarMood } from "../composables/useAvatarMood.js";
import { useChat } from "../composables/useChat.js";
import { useEventStream } from "../composables/useEventStream.js";
import { useMcpServers } from "../composables/useMcpServers.js";
import { useNotificationClick } from "../composables/useNotificationClick.js";
import { useNotifications } from "../composables/useNotifications.js";
import { usePresence } from "../composables/usePresence.js";
import { useSession } from "../composables/useSession.js";
import { useSubagents } from "../composables/useSubagents.js";
import { useUpdate } from "../composables/useUpdate.js";

const { logout } = useSession();
const { handlers: chatHandlers, messages, newReplies, status, isCallActive, addUserMessage, markAnswered } = useChat();
const { handlers: subagentHandlers, subagents, busySubagents } = useSubagents();
const { handlers: mcpHandlers } = useMcpServers();
const { hasUserMessage } = useEventStream({ ...chatHandlers, ...subagentHandlers, ...mcpHandlers });
const mood = useAvatarMood({ newReplies, status, busySubagents, isCallActive });
const { refresh: refreshNotifications } = useNotifications();
const { update, check: checkForUpdate } = useUpdate();

const view = ref("chat");
const settingsOpen = ref(false);
const hasUnreadReplies = ref(false);

watch(newReplies, () => (hasUnreadReplies.value = view.value !== "chat"));
watch(view, () => (hasUnreadReplies.value = false));

function openChat() {
  settingsOpen.value = false;
  view.value = "chat";
}

useNotificationClick(openChat);
usePresence();
onMounted(refreshNotifications);
onMounted(checkForUpdate);
</script>

<template>
  <main class="relative flex min-h-0 flex-1 flex-col">
    <div class="relative min-h-0 flex-1">
      <ChatView :messages="messages" :status="status" :mood="mood" :has-user-message="hasUserMessage"
        :class="{ invisible: view !== 'chat' }" :inert="view !== 'chat'" @sent="addUserMessage"
        @answered="markAnswered" />
      <KeepAlive>
        <ActivitiesView v-if="view === 'activities'" :subagents="subagents" />
      </KeepAlive>
      <SettingsButton :update-available="update.available" @click="settingsOpen = true" />
    </div>
    <MainNavigation v-model:view="view" :active-subagents="subagents.length" :has-unread-replies="hasUnreadReplies" />
    <SettingsPanel v-if="settingsOpen" @close="settingsOpen = false" @logout="logout" />
  </main>
</template>
