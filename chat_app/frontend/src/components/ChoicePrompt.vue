<script setup>
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import { ApiError, answerChoice } from "../api/client.js";

const props = defineProps({ message: { type: Object, required: true } });
const emit = defineEmits(["answered"]);
const { t } = useI18n();

const picked = ref([]);
const sending = ref(false);
const failed = ref(false);

const choice = computed(() => props.message.choice);
const answer = computed(() => props.message.answer);
const locked = computed(() => answer.value !== null || sending.value);
const selected = computed(() => answer.value?.selected ?? picked.value);

function change(option, checked) {
  if (!choice.value.multiple) {
    picked.value = [option];
    submit();
    return;
  }
  picked.value = checked ? [...picked.value, option] : picked.value.filter((other) => other !== option);
}

async function submit() {
  const options = choice.value.options.filter((option) => picked.value.includes(option));
  if (!options.length) return;

  sending.value = true;
  failed.value = false;
  try {
    const { timestamp } = await answerChoice(props.message.id, options);
    emit("answered", { id: props.message.id, selected: options, timestamp });
  } catch (error) {
    console.error(error);
    if (error instanceof ApiError && error.status === 409) {
      emit("answered", { id: props.message.id, selected: [], timestamp: null });
    } else {
      failed.value = true;
      if (!choice.value.multiple) picked.value = [];
    }
  } finally {
    sending.value = false;
  }
}
</script>

<template>
  <form class="mt-3 flex flex-col gap-2" @submit.prevent="submit">
    <fieldset :disabled="locked" class="flex min-w-0 flex-col gap-2">
      <label v-for="option in choice.options" :key="option"
        class="flex items-center gap-3 rounded-xl border px-3 py-2.5 transition-colors"
        :class="answer
          ? ['border-ink/5 bg-ink/3', selected.includes(option) ? 'font-semibold' : 'text-muted']
          : ['border-ink/10 bg-panel shadow-sm', locked ? 'cursor-default' : 'cursor-pointer hover:border-accent/50']">
        <input :type="choice.multiple ? 'checkbox' : 'radio'" :name="message.id" :value="option"
          :checked="selected.includes(option)" @change="change(option, $event.target.checked)"
          class="size-4.5 shrink-0 accent-accent disabled:opacity-60">
        <span class="min-w-0">{{ option }}</span>
      </label>
    </fieldset>

    <p v-if="answer" class="mt-1 flex items-center gap-1.5 text-sm text-muted">
      <svg class="size-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
        stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <rect x="5" y="11" width="14" height="10" rx="2" />
        <path d="M8 11V7a4 4 0 0 1 8 0v4" />
      </svg>
      {{ answer.time ? t("choice.answeredAt", { time: answer.time }) : t("choice.alreadyAnswered") }}
    </p>

    <div v-else-if="choice.multiple" class="mt-1 flex items-center justify-between gap-3">
      <span class="text-sm text-muted" role="status">{{
        picked.length ? t("choice.selected", picked.length) : t("choice.nothingSelected") }}</span>
      <button :disabled="locked || !picked.length"
        class="shrink-0 cursor-pointer rounded-full bg-accent px-4 py-2 text-sm font-semibold text-white shadow-md hover:bg-accent-hover focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:ring-offset-2 focus-visible:outline-none disabled:cursor-default disabled:bg-ink/10 disabled:text-muted disabled:shadow-none">
        {{ t("choice.send") }}
      </button>
    </div>

    <p v-if="failed" class="text-sm text-muted" role="alert">{{ t("choice.failed") }}</p>
  </form>
</template>
