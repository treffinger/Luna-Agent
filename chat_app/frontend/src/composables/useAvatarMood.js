import { computed, onBeforeUnmount, ref, watch } from "vue";

const SLEEP_AFTER_MS = 5 * 60_000;
const MIN_HOLD_MS = 1_000;

export function useAvatarMood({ messages, status, busySubagents, isCallActive }) {
  const asleep = ref(false);
  let sleepTimeout;
  let holdTimeout;
  let shownAt = 0;

  const activity = computed(() => {
    if (isCallActive.value) return "phone";
    if (status.value === "thinking") return "thinking";
    if (status.value || busySubagents.value) return "neutral";
    return null;
  });

  const target = computed(() => activity.value ?? (asleep.value ? "sleeping" : "happy"));
  const mood = ref(target.value);

  const newReplies = computed(() => messages.filter((message) => message.role === "assistant" && message.fresh).length);

  function stayAwake() {
    clearTimeout(sleepTimeout);
    asleep.value = false;
    sleepTimeout = setTimeout(() => (asleep.value = !activity.value), SLEEP_AFTER_MS);
  }

  function show() {
    if (mood.value === target.value) return;
    mood.value = target.value;
    shownAt = Date.now();
  }

  watch([activity, newReplies], stayAwake, { immediate: true });

  watch(target, (next) => {
    clearTimeout(holdTimeout);
    const remaining = next === "phone" ? 0 : shownAt + MIN_HOLD_MS - Date.now();
    if (remaining > 0) holdTimeout = setTimeout(show, remaining);
    else show();
  });

  onBeforeUnmount(() => {
    clearTimeout(sleepTimeout);
    clearTimeout(holdTimeout);
  });

  return mood;
}
