<script setup>
import { useI18n } from "vue-i18n";

import { useUpdate } from "../composables/useUpdate.js";

const COMMANDS = "git pull\ndocker compose up -d --build";

const { t } = useI18n();
const { update } = useUpdate();
</script>

<template>
  <section v-if="update.available" class="rounded-2xl border border-line bg-panel p-5">
    <h2 class="flex items-center gap-2 text-base font-semibold">
      <span class="size-2.5 shrink-0 rounded-full bg-red-600 dark:bg-red-400" aria-hidden="true"></span>
      {{ t("settings.update.title") }}
    </h2>
    <p class="mt-1 text-sm text-muted">
      {{ t("settings.update.available", { version: update.version }) }}
    </p>
    <a :href="update.url" target="_blank" rel="noopener noreferrer"
      class="mt-2 inline-block text-sm font-semibold text-accent underline">
      {{ t("settings.update.releaseNotes") }}
    </a>
    <p class="mt-4 text-sm">{{ t("settings.update.instructions") }}</p>
    <pre class="mt-2 overflow-x-auto rounded-xl bg-surface px-3 py-2 text-sm"><code>{{ COMMANDS }}</code></pre>
    <p class="mt-2 text-sm text-muted">{{ t("settings.update.podman") }}</p>
  </section>
</template>
