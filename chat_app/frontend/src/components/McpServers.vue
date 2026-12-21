<script setup>
import { ref } from "vue";
import { useI18n } from "vue-i18n";

import McpServerTools from "./McpServerTools.vue";
import { useMcpServers } from "../composables/useMcpServers.js";

const { t } = useI18n();
const { servers, failed, connect, disconnect } = useMcpServers();
const open = ref(new Set());

function onToggle(name, event) {
  if (event.target.open) open.value.add(name);
  else open.value.delete(name);
}

const buttonClass =
  "shrink-0 cursor-pointer rounded-full border border-line px-4 py-2 text-sm font-semibold hover:bg-surface focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none";

function canConnect({ auth, status }) {
  return auth === "oauth" && (status === "login_required" || status === "authorizing");
}

function canDisconnect({ auth, status }) {
  return auth === "oauth" && (status === "connected" || status === "unavailable");
}
</script>

<template>
  <section v-if="servers.length" class="rounded-2xl border border-line bg-panel p-5">
    <h2 class="text-base font-semibold">{{ t("settings.mcp.title") }}</h2>
    <p v-if="failed" class="mt-1 text-sm text-muted" role="alert">{{ t("settings.mcp.failed") }}</p>
    <ul class="mt-2 divide-y divide-line">
      <li v-for="server in servers" :key="server.name" class="py-3 last:pb-0">
        <div class="flex items-center justify-between gap-4">
          <div class="min-w-0">
            <h3 class="truncate text-sm font-semibold">{{ server.name }}</h3>
            <p class="mt-1 text-sm text-muted" aria-live="polite">{{ t(`settings.mcp.status.${server.status}`) }}</p>
          </div>
          <button v-if="canConnect(server)" type="button" :class="buttonClass" @click="connect(server.name)">
            {{ t(server.status === "authorizing" ? "settings.mcp.restart" : "settings.mcp.connect") }}
          </button>
          <button v-else-if="canDisconnect(server)" type="button" :class="buttonClass" @click="disconnect(server.name)">
            {{ t("settings.mcp.disconnect") }}
          </button>
        </div>
        <p v-if="server.error" class="mt-1 text-sm break-words text-muted">{{ server.error }}</p>
        <a v-if="server.authorization_url" :href="server.authorization_url" target="_blank" rel="noopener noreferrer"
          class="mt-2 inline-block text-sm font-semibold text-accent underline">
          {{ t("settings.mcp.openLogin") }}
        </a>
        <details class="mt-2" @toggle="onToggle(server.name, $event)">
          <summary
            class="cursor-pointer rounded text-sm font-semibold text-accent focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none">
            {{ t("settings.mcp.tools.title") }}
          </summary>
          <McpServerTools v-if="open.has(server.name)" :server="server.name" />
        </details>
      </li>
    </ul>
  </section>
</template>
