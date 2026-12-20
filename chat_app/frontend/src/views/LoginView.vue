<script setup>
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import LunaAvatar from "../avatar/LunaAvatar.vue";
import PixelBackground from "../components/PixelBackground.vue";
import { ApiError } from "../api/client.js";
import { AGENT_NAME } from "../config.js";
import { useSession } from "../composables/useSession.js";

const { t } = useI18n();
const { login } = useSession();

const password = ref("");
const visible = ref(false);
const submitting = ref(false);
const error = ref("");

const canSubmit = computed(() => password.value.length > 0 && !submitting.value);

async function submit() {
  if (!canSubmit.value) return;
  submitting.value = true;
  error.value = "";
  try {
    await login(password.value);
  } catch (failure) {
    error.value = failure instanceof ApiError && failure.status === 401 ? t("login.wrongPassword") : t("login.failed");
    if (!(failure instanceof ApiError)) console.error(failure);
  } finally {
    submitting.value = false;
  }
}
</script>

<template>
  <main class="relative flex min-h-0 flex-1 flex-col items-center overflow-y-auto px-7 pt-[max(env(safe-area-inset-top),2rem)] md:justify-center md:px-6">
    <PixelBackground class="background-full pointer-events-none" />

    <div class="relative flex w-full max-w-[25rem] flex-col items-center gap-4 max-md:mt-[min(9vh,8rem)]">
      <div class="w-full md:rounded-[2rem] md:border md:border-line md:bg-panel md:p-9 md:shadow-2xl md:shadow-ink/10">
        <LunaAvatar mood="happy"
          class="mx-auto flex size-[3.75rem] items-center justify-center overflow-hidden rounded-full border-2 border-gray-200 bg-panel p-0.5 dark:border-mauve-400" />
        <h1 class="mt-6 text-center font-display text-2xl leading-tight font-bold">{{ t("login.title") }}</h1>
        <p class="mt-2 text-center text-sm text-muted">{{ t("login.subtitle", { name: AGENT_NAME }) }}</p>

        <form class="mt-8" @submit.prevent="submit">
          <input type="text" name="username" :value="AGENT_NAME" autocomplete="username" tabindex="-1" aria-hidden="true"
            class="sr-only" readonly>
          <label for="password" class="block text-sm font-medium">{{ t("login.passwordLabel") }}</label>
          <div class="relative mt-2">
            <input id="password" v-model="password" :type="visible ? 'text' : 'password'" name="password"
              autocomplete="current-password" required :aria-invalid="error ? 'true' : undefined"
              :aria-describedby="error ? 'login-error' : undefined" :placeholder="t('login.passwordPlaceholder')"
              class="h-13 w-full rounded-2xl border border-ink/15 bg-panel pr-12 pl-4 text-base shadow-sm outline-none placeholder:text-muted focus-visible:ring-2 focus-visible:ring-accent/40">
            <button type="button" :aria-label="visible ? t('login.hidePassword') : t('login.showPassword')"
              :aria-pressed="visible" @click="visible = !visible"
              class="absolute inset-y-0 right-0 flex w-12 cursor-pointer items-center justify-center rounded-r-2xl text-ink/70 hover:text-ink focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:outline-none">
              <svg v-if="visible" class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M3 3l18 18M10.6 10.6a2 2 0 0 0 2.8 2.8M9.9 5.1A9.8 9.8 0 0 1 12 5c5 0 8.5 4 9.5 7a11.7 11.7 0 0 1-2.3 3.6M6.6 6.6A11.6 11.6 0 0 0 2.5 12c1 3 4.5 7 9.5 7a9.7 9.7 0 0 0 4.1-.9" />
              </svg>
              <svg v-else class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M2.5 12C3.5 9 7 5 12 5s8.5 4 9.5 7c-1 3-4.5 7-9.5 7s-8.5-4-9.5-7z" />
                <circle cx="12" cy="12" r="3" />
              </svg>
            </button>
          </div>

          <p id="login-error" role="alert" class="mt-3 text-sm text-red-600 empty:hidden dark:text-red-400">{{ error }}</p>

          <button :disabled="!canSubmit"
            class="mt-4 h-13 w-full cursor-pointer rounded-2xl bg-accent text-base font-semibold text-white shadow-md hover:bg-accent-hover focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:ring-offset-2 focus-visible:outline-none disabled:cursor-default disabled:bg-surface disabled:text-muted disabled:shadow-none">
            {{ submitting ? t("login.submitting") : t("login.submit") }}
          </button>
        </form>
      </div>

      <p class="text-center text-xs text-muted max-md:fixed max-md:inset-x-0 max-md:bottom-[max(env(safe-area-inset-bottom),1.5rem)]">
        {{ t("login.footer", { name: AGENT_NAME }) }}
      </p>
    </div>
  </main>
</template>
