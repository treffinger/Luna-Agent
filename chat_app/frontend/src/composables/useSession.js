import { ref } from "vue";

import { getJson, postJson, setUnauthorizedHandler } from "../api/client.js";
import { currentSubscription } from "../lib/push.js";

const authenticated = ref(false);
const language = ref("en");
const maxUploadBytes = ref(0);
const pushPublicKey = ref(null);

setUnauthorizedHandler(() => {
  authenticated.value = false;
});

async function load() {
  try {
    const session = await getJson("/api/session");
    authenticated.value = session.authenticated;
    language.value = session.language;
    maxUploadBytes.value = session.max_upload_bytes;
    pushPublicKey.value = session.push_public_key;
  } catch (error) {
    authenticated.value = false;
    console.error(error);
  }
}

async function login(password) {
  await postJson("/api/login", { password });
  await load();
}

async function logout() {
  const subscription = pushPublicKey.value ? await currentSubscription().catch(() => null) : null;
  try {
    await postJson("/api/logout", { endpoint: subscription?.endpoint });
  } finally {
    authenticated.value = false;
    await subscription?.unsubscribe().catch(console.error);
  }
}

export function useSession() {
  return { authenticated, language, maxUploadBytes, pushPublicKey, load, login, logout };
}
