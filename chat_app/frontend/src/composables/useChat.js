import { computed, onBeforeUnmount, reactive, ref } from "vue";

import { EMOJIS } from "../lib/emojis.js";
import { timeOf } from "../lib/time.js";

const STALE_AFTER_MS = 30_000;

export function useChat() {
  const messages = reactive([]);
  const earlyReads = new Set();
  const status = ref(null);
  const isCallActive = ref(false);
  const newReplies = computed(() => messages.filter((message) => message.role === "assistant" && message.fresh).length);

  let statusTimeout;
  let callTimeout;

  function addMessage({ id, role, content, timestamp, attachments, choice = null }, fresh) {
    if (messages.some((message) => message.id === id)) return;
    messages.push({
      id,
      role,
      content,
      time: timeOf(timestamp),
      day: timestamp.slice(0, 10),
      attachments,
      choice,
      answer: null,
      reactions: "",
      read: earlyReads.has(id),
      fresh,
    });
  }

  function findMessage(id) {
    return messages.find((message) => message.id === id);
  }

  function markAnswered({ id, selected, timestamp }) {
    const message = findMessage(id);
    if (message) message.answer = { selected, time: timestamp ? timeOf(timestamp) : null };
  }

  function updateStatus(action) {
    clearTimeout(statusTimeout);
    if (action) statusTimeout = setTimeout(() => (status.value = null), STALE_AFTER_MS);
    status.value = action;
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
    choice_answer: ({ message_id, selected, timestamp }) => markAnswered({ id: message_id, selected, timestamp }),
    read: ({ message_id }) => {
      earlyReads.add(message_id);
      const message = findMessage(message_id);
      if (message) message.read = true;
    },
    status: ({ action }) => updateStatus(action),
    call: ({ active }) => updateCall(active),
  };

  onBeforeUnmount(() => {
    clearTimeout(statusTimeout);
    clearTimeout(callTimeout);
  });

  return {
    handlers,
    messages,
    newReplies,
    status,
    isCallActive,
    addUserMessage: (sent) => addMessage({ ...sent, role: "user" }, true),
    markAnswered,
  };
}
