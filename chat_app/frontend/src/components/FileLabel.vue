<script setup>
defineProps({ name: { type: String, required: true } });
</script>

<template>
  <span class="flex min-w-0 items-center gap-2">
    <svg class="size-5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
      stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8zm0 0v5h5" />
    </svg>
    <span class="min-w-0 wrap-anywhere">{{ name }}</span>
  </span>
</template>
