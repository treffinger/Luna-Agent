self.addEventListener("install", () => self.skipWaiting());

self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));

self.addEventListener("push", (event) => {
  const { title, body, tag, icon, badge } = event.data.json();
  event.waitUntil(self.registration.showNotification(title, { body, tag, icon, badge }));
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  event.waitUntil(openChat());
});

async function openChat() {
  const windows = await self.clients.matchAll({ type: "window", includeUncontrolled: true });
  const existing = windows.find((client) => "focus" in client);
  if (!existing) return self.clients.openWindow("/");
  existing.postMessage({ type: "notification-click" });
  return existing.focus();
}
