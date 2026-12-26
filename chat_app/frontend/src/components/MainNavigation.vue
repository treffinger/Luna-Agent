<script setup>
import { LayersIcon, MessageCircleIcon } from "@lucide/vue";
import { useI18n } from "vue-i18n";

const VIEWS = [
  { id: "chat", icon: MessageCircleIcon },
  { id: "activities", icon: LayersIcon },
];

defineProps({
  activeSubagents: { type: Number, required: true },
  hasUnreadReplies: { type: Boolean, required: true },
});
const view = defineModel("view", { type: String, required: true });
const { t } = useI18n();
</script>

<template>
  <nav :aria-label="t('navigation.label')"
    class="main-navigation z-10 shrink-0 border-t border-line bg-canvas px-3 pt-2 md:absolute md:top-[max(env(safe-area-inset-top),0.75rem)] md:left-[max(env(safe-area-inset-left),1.5rem)] md:border-0 md:bg-transparent md:p-0">
    <ul class="flex h-13 rounded-full bg-surface p-1 md:h-11">
      <li v-for="{ id, icon } in VIEWS" :key="id" class="flex-1 md:flex-none">
        <button type="button" :aria-current="view === id ? 'page' : undefined" @click="view = id"
          class="flex size-full cursor-pointer items-center justify-center gap-2.5 rounded-full px-4 text-sm font-semibold text-muted transition-colors hover:text-ink focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none aria-[current=page]:bg-panel aria-[current=page]:text-ink aria-[current=page]:shadow-md dark:aria-[current=page]:bg-line">
          <span class="relative shrink-0">
            <component :is="icon" class="size-4.5" />
            <span v-if="id === 'chat' && hasUnreadReplies" aria-hidden="true"
              class="absolute -top-1 -right-1 size-2.5 rounded-full bg-red-600 ring-2 ring-surface dark:bg-red-400" />
          </span>
          {{ t(`navigation.${id}`) }}
          <span v-if="id === 'chat' && hasUnreadReplies" class="sr-only">{{ t("navigation.unread") }}</span>
          <template v-if="id === 'activities' && activeSubagents">
            <span aria-hidden="true"
              class="flex h-5 min-w-5 items-center justify-center rounded-full bg-ink/10 px-1.5 text-xs text-ink tabular-nums">{{ activeSubagents }}</span>
            <span class="sr-only">{{ t("activities.count", activeSubagents) }}</span>
          </template>
        </button>
      </li>
    </ul>
  </nav>
</template>
