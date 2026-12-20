import { onBeforeUnmount, onMounted, reactive, ref } from "vue";

import { useSession } from "./useSession.js";
import { getHistory } from "../api/client.js";
import { EMOJIS } from "../lib/emojis.js";
import { timeOf } from "../lib/time.js";

const STALE_AFTER_MS = 30_000;
const RECONNECT_DELAY_MS = 3_000;

export function useChatStream() {
  const session = useSession();
  const messages = reactive([]);
  const earlyReads = new Set();
  const status = ref(null);
  const activeTasks = ref(0);
  const busySubagents = ref(false);
  const isCallActive = ref(false);

  let source = null;
  let lastSeq = 0;
  let disposed = false;
  let statusTimeout;
  let activityTimeout;
  let callTimeout;
  let reconnectTimeout;

  function addMessage({ id, role, content, timestamp, attachments }, fresh) {
    if (messages.some((message) => message.id === id)) return;
    messages.push({
      id,
      role,
      content,
      time: timeOf(timestamp),
      day: timestamp.slice(0, 10),
      attachments,
      reactions: "",
      read: earlyReads.has(id),
      fresh,
    });
  }

  function findMessage(id) {
    return messages.find((message) => message.id === id);
  }

  function updateStatus(action) {
    clearTimeout(statusTimeout);
    if (action) statusTimeout = setTimeout(() => (status.value = null), STALE_AFTER_MS);
    status.value = action;
  }

  function updateActivity(subagents) {
    clearTimeout(activityTimeout);
    activityTimeout = setTimeout(() => updateActivity([]), STALE_AFTER_MS);
    activeTasks.value = subagents.length;
    busySubagents.value = subagents.some((subagent) => subagent.busy);
  }

  function updateCall(active) {
    clearTimeout(callTimeout);
    if (active) callTimeout = setTimeout(() => (isCallActive.value = false), STALE_AFTER_MS);
    isCallActive.value = active;
  }

  const handlers = {
    message: (data, { role, fresh }) => addMessage({ ...data, role }, fresh),
    reaction: ({ message_id, emoji }) => {
      const message = findMessage(message_id);
      if (message) message.reactions += EMOJIS[emoji] ?? emoji;
    },
    read: ({ message_id }) => {
      earlyReads.add(message_id);
      const message = findMessage(message_id);
      if (message) message.read = true;
    },
    activity: ({ subagents }) => updateActivity(subagents),
    status: ({ action }) => updateStatus(action),
    call: ({ active }) => updateCall(active),
  };

  function handle(data, context = { role: "assistant", fresh: true }) {
    handlers[data.type]?.(data, context);
  }

  async function loadHistory() {
    try {
      const page = await getHistory();
      for (const { role, element } of page.items) handle(element, { role, fresh: false });
      lastSeq = page.last_seq;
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
    clearTimeout(statusTimeout);
    clearTimeout(activityTimeout);
    clearTimeout(callTimeout);
    source?.close();
  });

  return {
    messages,
    status,
    activeTasks,
    busySubagents,
    isCallActive,
    addUserMessage: (sent) => addMessage({ ...sent, role: "user" }, true),
  };
}
