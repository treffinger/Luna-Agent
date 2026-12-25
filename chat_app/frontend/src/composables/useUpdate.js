import { ref } from "vue";

import { getJson } from "../api/client.js";

const update = ref({ available: false, version: null, url: null });

export function useUpdate() {
  async function check() {
    try {
      update.value = await getJson("/api/update");
    } catch (error) {
      console.error(error);
    }
  }

  return { update, check };
}
