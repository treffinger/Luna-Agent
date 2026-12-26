<script setup>
import { useSession } from "./composables/useSession.js";
import LoginView from "./views/LoginView.vue";
import MainView from "./views/MainView.vue";

const { authenticated } = useSession();
</script>

<template>
  <MainView v-if="authenticated" />
  <LoginView v-else />
</template>
