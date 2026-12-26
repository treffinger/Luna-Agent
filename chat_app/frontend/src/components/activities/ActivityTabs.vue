<script setup>
import { useTemplateRef } from "vue";
import { useI18n } from "vue-i18n";

const props = defineProps({
  tabs: { type: Array, required: true },
  panelId: { type: String, required: true },
});
const selected = defineModel({ type: String, required: true });
const { t } = useI18n();

const buttons = useTemplateRef("buttons");

function move(step) {
  const { tabs } = props;
  const index = (tabs.indexOf(selected.value) + step + tabs.length) % tabs.length;
  selected.value = tabs[index];
  buttons.value[index].focus();
}
</script>

<template>
  <div role="tablist" :aria-label="t('activities.title')" class="flex gap-6"
    @keydown.left.prevent="move(-1)" @keydown.right.prevent="move(1)">
    <button v-for="tab in tabs" :id="`${panelId}-${tab}`" :key="tab" ref="buttons" type="button" role="tab"
      :aria-selected="selected === tab" :aria-controls="panelId" :tabindex="selected === tab ? 0 : -1"
      @click="selected = tab"
      class="-mb-px h-11 cursor-pointer border-b-3 border-transparent font-semibold text-muted hover:text-ink focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none aria-selected:border-accent aria-selected:text-ink">
      {{ t(`activities.tabs.${tab}`) }}
    </button>
  </div>
</template>
