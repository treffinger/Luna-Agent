import { ref } from "vue";

import { getJson, postJson, putJson } from "../api/client.js";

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

  const toolsUrl = (name) => `/api/mcp/${encodeURIComponent(name)}/tools`;
  const loadTools = (name) => getJson(toolsUrl(name));
  const setToolPermission = (name, tool, permission) =>
    putJson(`${toolsUrl(name)}/${encodeURIComponent(tool)}`, { permission });

  return { handlers, servers, failed, connect, disconnect, loadTools, setToolPermission };
}
