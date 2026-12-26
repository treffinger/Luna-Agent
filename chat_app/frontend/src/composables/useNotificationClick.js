import { onBeforeUnmount, onMounted } from "vue";

export function useNotificationClick(onClick) {
  const serviceWorker = navigator.serviceWorker;

  function onMessage({ data }) {
    if (data?.type === "notification-click") onClick();
  }

  onMounted(() => serviceWorker?.addEventListener("message", onMessage));
  onBeforeUnmount(() => serviceWorker?.removeEventListener("message", onMessage));
}
