import { onBeforeUnmount, onMounted, ref } from "vue";

import { useSession } from "./useSession.js";
import { getHistory } from "../api/client.js";

const RECONNECT_DELAY_MS = 3_000;

export function useEventStream(handlers) {
  const session = useSession();
  const hasUserMessage = ref(null);

  let source = null;
  let lastSeq = 0;
  let disposed = false;
  let reconnectTimeout;

  function handle(data, context = { role: "assistant", fresh: true }) {
    handlers[data.type]?.(data, context);
  }

  async function loadHistory() {
    try {
      const page = await getHistory();
      for (const { role, element } of page.items) handle(element, { role, fresh: false });
      lastSeq = page.last_seq;
      hasUserMessage.value = page.has_user_message;
    } catch (error) {
      console.error(error);
    }
  }

  function connect() {
    clearTimeout(reconnectTimeout);
    source?.close();
    source = new EventSource(`/stream?after=${lastSeq}`);
    source.onmessage = (event) => {
      lastSeq = Math.max(lastSeq, Number(event.lastEventId) || 0);
      handle(JSON.parse(event.data));
    };
    source.onerror = async () => {
      if (source.readyState !== EventSource.CLOSED) return;
      await session.load();
      if (session.authenticated.value) reconnectTimeout = setTimeout(connect, RECONNECT_DELAY_MS);
    };
  }

  function reconnectIfStale() {
    if (document.visibilityState === "visible" && source?.readyState !== EventSource.OPEN) connect();
  }

  onMounted(async () => {
    await loadHistory();
    if (disposed) return;
    connect();
    document.addEventListener("visibilitychange", reconnectIfStale);
  });

  onBeforeUnmount(() => {
    disposed = true;
    document.removeEventListener("visibilitychange", reconnectIfStale);
    clearTimeout(reconnectTimeout);
    source?.close();
  });

  return { hasUserMessage };
}
