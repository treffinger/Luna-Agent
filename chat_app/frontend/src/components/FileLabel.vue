<script setup>
import { FileIcon } from "@lucide/vue";

defineProps({ name: { type: String, required: true } });
</script>

<template>
  <span class="flex min-w-0 items-center gap-2">
    <FileIcon class="size-5 shrink-0" />
    <span class="min-w-0 wrap-anywhere">{{ name }}</span>
  </span>
</template>
