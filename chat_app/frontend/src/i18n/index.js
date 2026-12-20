import { createI18n } from "vue-i18n";

import de from "./locales/de.json";
import en from "./locales/en.json";

export function createTranslator(locale) {
  return createI18n({
    legacy: false,
    locale,
    fallbackLocale: "en",
    messages: { de, en },
  });
}
