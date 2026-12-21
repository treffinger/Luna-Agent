<script setup>
import { onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";

import ToggleSwitch from "./ToggleSwitch.vue";
import { AGENT_NAME } from "../config.js";
import { useMcpServers } from "../composables/useMcpServers.js";

const props = defineProps({
  server: { type: String, required: true },
});

const { t } = useI18n();
const { loadTools, setToolPermission } = useMcpServers();

const tools = ref(null);
const failed = ref(false);
const pending = ref(new Set());

async function load() {
  try {
    tools.value = await loadTools(props.server);
  } catch (error) {
    console.error(error);
    failed.value = true;
  }
}

async function toggle(tool) {
  failed.value = false;
  pending.value.add(tool.name);
  try {
    const result = await setToolPermission(
      props.server,
      tool.name,
      tool.permission === "allowed" ? "forbidden" : "allowed",
    );
    tool.permission = result.permission;
  } catch (error) {
    console.error(error);
    failed.value = true;
  } finally {
    pending.value.delete(tool.name);
  }
}

onMounted(load);
</script>

<template>
  <div class="mt-2">
    <p class="text-sm text-muted">{{ t("settings.mcp.tools.hint", { name: AGENT_NAME }) }}</p>
    <p v-if="failed" class="mt-2 text-sm text-muted" role="alert">{{ t("settings.mcp.tools.failed") }}</p>
    <p v-if="tools === null && !failed" class="mt-2 text-sm text-muted">{{ t("settings.mcp.tools.loading") }}</p>
    <p v-else-if="tools && !tools.length" class="mt-2 text-sm text-muted">{{ t("settings.mcp.tools.empty") }}</p>
    <ul v-else-if="tools" class="mt-1 divide-y divide-line">
      <li v-for="tool in tools" :key="tool.name" class="flex items-center justify-between gap-4 py-2">
        <div class="min-w-0">
          <h4 class="truncate font-mono text-sm">{{ tool.name }}</h4>
          <p v-if="tool.description" class="mt-0.5 line-clamp-2 text-sm text-muted">{{ tool.description }}</p>
        </div>
        <ToggleSwitch :checked="tool.permission === 'allowed'" :disabled="pending.has(tool.name)"
          :aria-label="tool.name" @toggle="toggle(tool)" />
      </li>
    </ul>
  </div>
</template>
