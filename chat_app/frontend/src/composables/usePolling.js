import { onActivated, onBeforeUnmount, onDeactivated, onMounted, shallowRef } from "vue";

export function usePolling(fetchData, intervalMs) {
  const data = shallowRef(null);
  const error = shallowRef(null);

  let attached = false;
  let active = false;
  let cycle = 0;
  let timer;

  async function run(current) {
    try {
      const result = await fetchData(data.value);
      if (current !== cycle) return;
      data.value = result;
      error.value = null;
    } catch (failure) {
      if (current !== cycle) return;
      if (!error.value) console.error(failure);
      error.value = failure;
    }
    timer = setTimeout(run, intervalMs, current);
  }

  function refresh() {
    clearTimeout(timer);
    cycle += 1;
    if (active) run(cycle);
  }

  function update() {
    const next = attached && document.visibilityState === "visible";
    if (next === active) return;
    active = next;
    refresh();
  }

  function attach() {
    attached = true;
    update();
  }

  function detach() {
    attached = false;
    update();
  }

  onMounted(() => {
    document.addEventListener("visibilitychange", update);
    attach();
  });
  onActivated(attach);
  onDeactivated(detach);
  onBeforeUnmount(() => {
    document.removeEventListener("visibilitychange", update);
    detach();
  });

  return { data, error, refresh };
}
