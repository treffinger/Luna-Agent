import { computed, ref } from "vue";

import { useSession } from "./useSession.js";
import { deleteJson, postJson } from "../api/client.js";
import { currentSubscription, pushSupport, subscribe } from "../lib/push.js";

const SUBSCRIPTION_URL = "/api/push/subscription";

const state = ref("loading");
const failed = ref(false);
const busy = ref(false);

export function useNotifications() {
  const { pushPublicKey } = useSession();
  const available = computed(() => Boolean(pushPublicKey.value));

  async function refresh() {
    failed.value = false;
    if (!available.value) {
      state.value = "unavailable";
      return;
    }
    const support = pushSupport();
    if (support !== "ready") {
      state.value = support;
      return;
    }
    const subscription = await currentSubscription();
    state.value = subscription ? "on" : "off";
    if (subscription) await postJson(SUBSCRIPTION_URL, subscription.toJSON()).catch(console.error);
  }

  async function enable() {
    busy.value = true;
    failed.value = false;
    try {
      const permission = await Notification.requestPermission();
      if (permission !== "granted") {
        state.value = permission === "denied" ? "blocked" : "off";
        return;
      }
      const subscription = await subscribe(pushPublicKey.value);
      await postJson(SUBSCRIPTION_URL, subscription.toJSON());
      state.value = "on";
    } catch (error) {
      console.error(error);
      failed.value = true;
    } finally {
      busy.value = false;
    }
  }

  async function disable() {
    busy.value = true;
    failed.value = false;
    try {
      const subscription = await currentSubscription();
      if (subscription) {
        await deleteJson(SUBSCRIPTION_URL, { endpoint: subscription.endpoint });
        await subscription.unsubscribe();
      }
      state.value = "off";
    } catch (error) {
      console.error(error);
      failed.value = true;
    } finally {
      busy.value = false;
    }
  }

  return { state, failed, busy, refresh, enable, disable };
}
