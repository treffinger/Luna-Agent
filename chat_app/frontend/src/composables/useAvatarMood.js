import { computed, onBeforeUnmount, ref, watch } from "vue";

const SLEEP_AFTER_MS = 5 * 60_000;
const MIN_HOLD_MS = 1_000;
const LAPTOP_LINGER_MS = 5_000;

export function useAvatarMood({ newReplies, status, subagents, isCallActive }) {
  const asleep = ref(false);
  const atLaptop = ref(false);
  let sleepTimeout;
  let holdTimeout;
  let laptopTimeout;
  let shownAt = 0;

  const actions = computed(() => [
    ...(status.value ? [status.value] : []),
    ...subagents.value.filter(({ busy }) => busy).map(({ action }) => action ?? "thinking"),
  ]);
  const usesTool = computed(() => actions.value.some((action) => action !== "thinking"));

  const activity = computed(() => {
    if (isCallActive.value) return "phone";
    if (!actions.value.length) return null;
    return usesTool.value || atLaptop.value ? "working" : "thinking";
  });

  const target = computed(() => activity.value ?? (asleep.value ? "sleeping" : "happy"));
  const mood = ref(target.value);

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

  watch(usesTool, (active) => {
    clearTimeout(laptopTimeout);
    if (active) atLaptop.value = true;
    else laptopTimeout = setTimeout(() => (atLaptop.value = false), LAPTOP_LINGER_MS);
  });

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
    clearTimeout(laptopTimeout);
  });

  return mood;
}
