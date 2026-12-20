<script setup>
import { useSession } from "./composables/useSession.js";
import ChatView from "./views/ChatView.vue";
import LoginView from "./views/LoginView.vue";

const { authenticated } = useSession();
</script>

<template>
  <ChatView v-if="authenticated" />
  <LoginView v-else />
</template>
