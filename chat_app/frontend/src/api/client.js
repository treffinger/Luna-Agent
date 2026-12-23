export class ApiError extends Error {
  constructor(status) {
    super(`Request failed (${status})`);
    this.status = status;
  }
}

let onUnauthorized = () => {};

export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler;
}

async function request(url, init = {}) {
  const response = await fetch(url, {
    ...init,
    headers: { "X-Requested-With": "chat", ...init.headers },
  });
  if (response.status === 401 && url !== "/api/login") onUnauthorized();
  if (!response.ok) throw new ApiError(response.status);
  return response.json();
}

export const getJson = (url) => request(url);

export const getHistory = () => request("/api/history");

export const postJson = (url, body, options = {}) =>
  request(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    ...options,
  });

export const putJson = (url, body) =>
  request(url, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

export const deleteJson = (url, body) =>
  request(url, {
    method: "DELETE",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

export const answerChoice = (messageId, selected) =>
  postJson(`/api/messages/${encodeURIComponent(messageId)}/answer`, { selected });

export function sendMessage(content, files) {
  const body = new FormData();
  body.append("content", content);
  for (const file of files) body.append("files", file);
  return request("/messages", { method: "POST", body });
}
