import { onBeforeUnmount, ref } from "vue";

const STALE_AFTER_MS = 30_000;

export function useSubagents() {
  const subagents = ref([]);

  let staleTimeout;

  const handlers = {
    activity: (data) => {
      clearTimeout(staleTimeout);
      staleTimeout = setTimeout(() => (subagents.value = []), STALE_AFTER_MS);
      subagents.value = data.subagents;
    },
  };

  onBeforeUnmount(() => clearTimeout(staleTimeout));

  return { handlers, subagents };
}
