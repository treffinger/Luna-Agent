<script setup>
import { useI18n } from "vue-i18n";

import SubagentCard from "./SubagentCard.vue";
import { useMediaQuery } from "../../composables/useMediaQuery.js";
import { AGENT_NAME } from "../../config.js";

defineProps({ subagents: { type: Array, required: true } });
const { t } = useI18n();
const isWide = useMediaQuery("(width >= 48rem)");
</script>

<template>
  <ul v-if="subagents.length" class="grid grid-cols-1 items-start gap-3 md:grid-cols-2 md:gap-4">
    <SubagentCard v-for="(subagent, index) in subagents" :key="subagent.agent_id" :subagent="subagent"
      :initially-expanded="isWide || index === 0" />
  </ul>
  <p v-else class="py-16 text-center text-muted">{{ t("activities.nothingActive", { name: AGENT_NAME }) }}</p>
</template>
