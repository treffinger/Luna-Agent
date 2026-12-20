import { onBeforeUnmount, onMounted } from "vue";

import { useSession } from "./useSession.js";
import { postJson } from "../api/client.js";

const HEARTBEAT_MS = 20_000;

export function usePresence() {
  const { pushPublicKey } = useSession();
  const clientId = crypto.randomUUID();
  let timer;

  const isVisible = () => document.visibilityState === "visible";

  function report(visible) {
    postJson("/api/presence", { client_id: clientId, visible }, { keepalive: true }).catch(() => {});
  }

  const reportCurrent = () => report(isVisible());
  const reportHidden = () => report(false);
  const heartbeat = () => isVisible() && report(true);

  onMounted(() => {
    if (!pushPublicKey.value) return;
    reportCurrent();
    timer = setInterval(heartbeat, HEARTBEAT_MS);
    document.addEventListener("visibilitychange", reportCurrent);
    window.addEventListener("pagehide", reportHidden);
  });

  onBeforeUnmount(() => {
    if (!pushPublicKey.value) return;
    clearInterval(timer);
    document.removeEventListener("visibilitychange", reportCurrent);
    window.removeEventListener("pagehide", reportHidden);
    reportHidden();
  });
}
