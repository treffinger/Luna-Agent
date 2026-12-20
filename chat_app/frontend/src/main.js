import { createApp } from "vue";

import App from "./App.vue";
import { useSession } from "./composables/useSession.js";
import { createTranslator } from "./i18n/index.js";
import { trackViewport } from "./lib/viewport.js";
import "./style.css";

const session = useSession();
await session.load();

document.documentElement.lang = session.language.value;
trackViewport();

createApp(App).use(createTranslator(session.language.value)).mount("#app");
