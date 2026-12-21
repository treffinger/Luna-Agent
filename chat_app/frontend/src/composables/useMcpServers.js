import { ref } from "vue";

import { postJson } from "../api/client.js";

const servers = ref([]);
const failed = ref(false);

export function useMcpServers() {
  const handlers = {
    mcp_servers: (data) => (servers.value = data.servers),
  };

  async function post(name, action, body) {
    failed.value = false;
    try {
      await postJson(`/api/mcp/${encodeURIComponent(name)}/${action}`, body);
    } catch (error) {
      console.error(error);
      failed.value = true;
    }
  }

  const connect = (name) => post(name, "login", { origin: window.location.origin });
  const disconnect = (name) => post(name, "logout", {});

  return { handlers, servers, failed, connect, disconnect };
}
