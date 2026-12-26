const { randomUUID } = require("node:crypto");
const { createServer } = require("node:http");

const PORT = 8004;
const SIZE = { width: 1280, height: 720 };
const QUALITY = 60;
const IDLE_STOP_MS = 5_000;
const FIRST_FRAME_TIMEOUT_MS = 1_000;
const SCREENSHOT_TIMEOUT_MS = 5_000;
const PATH = /^\/pages\/([0-9a-f-]{36})\/frame$/;

const livePages = new Map();

class LivePage {
  constructor(page) {
    this.page = page;
    this.image = null;
    this.sequence = Date.now();
    this.firstFrame = null;
    this.stopTimer = null;
    this.transition = Promise.resolve();
  }

  async frame(after) {
    clearTimeout(this.stopTimer);
    this.stopTimer = setTimeout(() => this.stop(), IDLE_STOP_MS).unref();
    this.firstFrame ??= this.start();
    await this.firstFrame;

    const isNew = after !== this.sequence;
    return {
      url: this.page.url(),
      sequence: this.sequence,
      image: isNew ? this.image.toString("base64") : null,
    };
  }

  async start() {
    try {
      const painted = new Promise((resolve) => (this.onPainted = resolve));
      this.transition = this.transition.then(() =>
        this.page.screencast.start({ size: SIZE, quality: QUALITY, onFrame: ({ data }) => this.receive(data) }),
      );
      await this.transition;

      const timeout = new Promise((resolve) => setTimeout(resolve, FIRST_FRAME_TIMEOUT_MS));
      await Promise.race([painted, timeout]);
      if (this.image) return;

      const screenshot = await this.page.screenshot({
        type: "jpeg",
        quality: QUALITY,
        scale: "css",
        timeout: SCREENSHOT_TIMEOUT_MS,
      });
      if (!this.image) this.receive(screenshot);
    } catch (error) {
      this.stop();
      throw error;
    }
  }

  receive(data) {
    this.image = data;
    this.sequence += 1;
    this.onPainted();
  }

  stop() {
    clearTimeout(this.stopTimer);
    this.firstFrame = null;
    this.image = null;
    this.transition = this.transition.then(() => this.page.screencast.stop()).catch(() => {});
  }
}

async function handle(request, response) {
  const url = new URL(request.url, "http://localhost");
  const livePage = livePages.get(PATH.exec(url.pathname)?.[1]);
  if (request.method !== "GET" || !livePage) {
    response.writeHead(404).end();
    return;
  }

  const after = url.searchParams.has("after") ? Number(url.searchParams.get("after")) : null;
  const frame = await livePage.frame(after);
  response.writeHead(200, { "Content-Type": "application/json", "Cache-Control": "no-store" });
  response.end(JSON.stringify(frame));
}

const server = createServer((request, response) => {
  handle(request, response).catch((error) => {
    console.error("Could not deliver a frame of the live view:", error);
    if (!response.headersSent) response.writeHead(503);
    response.end();
  });
});
server.on("error", (error) => console.error("The live view is not available:", error));
server.listen(PORT, "0.0.0.0");

module.exports.default = async ({ page }) => {
  const id = randomUUID();
  page.liveViewId = id;
  livePages.set(id, new LivePage(page));
  page.once("close", () => {
    clearTimeout(livePages.get(id)?.stopTimer);
    livePages.delete(id);
  });
};
