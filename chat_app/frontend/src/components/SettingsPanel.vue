<script setup>
import { computed, onBeforeUnmount, onMounted, useTemplateRef } from "vue";
import { useI18n } from "vue-i18n";

import MaskIcon from "./MaskIcon.vue";
import McpServers from "./McpServers.vue";
import logoutIcon from "../assets/logout.svg";
import { AGENT_NAME } from "../config.js";
import { useNotifications } from "../composables/useNotifications.js";

const emit = defineEmits(["close", "logout"]);
const { t } = useI18n();
const { state, failed, busy, enable, disable } = useNotifications();

const closeButton = useTemplateRef("closeButton");

const switchable = computed(() => state.value === "on" || state.value === "off");
const hint = computed(() => {
  if (failed.value) return t("settings.notifications.failed");
  return t(`settings.notifications.${state.value}`, { name: AGENT_NAME });
});

function toggle() {
  return state.value === "on" ? disable() : enable();
}

function onKeydown(event) {
  if (event.key === "Escape") emit("close");
}

onMounted(() => {
  closeButton.value.focus();
  window.addEventListener("keydown", onKeydown);
});

onBeforeUnmount(() => window.removeEventListener("keydown", onKeydown));
</script>

<template>
  <div role="dialog" aria-modal="true" :aria-label="t('settings.title')"
    class="absolute inset-0 z-20 flex flex-col overflow-y-auto bg-canvas px-5 pt-[max(env(safe-area-inset-top),0.75rem)] pb-[max(env(safe-area-inset-bottom),1.5rem)] md:px-6">
    <div class="mx-auto flex w-full max-w-[34rem] flex-col gap-8">
      <header class="flex items-center justify-between">
        <h1 class="font-display text-2xl leading-tight font-bold">{{ t("settings.title") }}</h1>
        <button ref="closeButton" type="button" :aria-label="t('settings.close')" :title="t('settings.close')"
          @click="emit('close')"
          class="flex size-11 cursor-pointer items-center justify-center rounded-full text-muted hover:bg-surface focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none">
          <svg class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
            stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M18 6 6 18M6 6l12 12" />
          </svg>
        </button>
      </header>

      <section v-if="state !== 'unavailable'" class="rounded-2xl border border-line bg-panel p-5">
        <div class="flex items-center justify-between gap-4">
          <div>
            <h2 id="notifications-label" class="text-base font-semibold">{{ t("settings.notifications.title") }}</h2>
            <p id="notifications-hint" class="mt-1 text-sm text-muted">{{ hint }}</p>
          </div>
          <button type="button" role="switch" :aria-checked="state === 'on'" aria-labelledby="notifications-label"
            aria-describedby="notifications-hint" :disabled="!switchable || busy" @click="toggle"
            class="relative h-7 w-12 shrink-0 cursor-pointer rounded-full bg-surface transition-colors focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:ring-offset-2 focus-visible:outline-none disabled:cursor-default disabled:opacity-50 aria-checked:bg-accent">
            <span
              class="absolute top-0.5 left-0.5 size-6 rounded-full bg-white shadow transition-transform"
              :class="state === 'on' ? 'translate-x-5' : ''" />
          </button>
        </div>
      </section>

      <McpServers />

      <button type="button" @click="emit('logout')"
        class="flex h-13 w-full cursor-pointer items-center justify-center gap-2 rounded-2xl border border-line bg-panel text-base font-semibold hover:bg-surface focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none">
        <MaskIcon :src="logoutIcon" class="size-5" />
        {{ t("chat.logout") }}
      </button>
    </div>
  </div>
</template>
