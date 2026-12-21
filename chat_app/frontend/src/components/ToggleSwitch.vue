<script setup>
defineProps({
  checked: { type: Boolean, required: true },
  disabled: { type: Boolean, default: false },
});

const emit = defineEmits(["toggle"]);
</script>

<template>
  <button type="button" role="switch" :aria-checked="checked" :disabled="disabled" @click="emit('toggle')"
    class="relative h-7 w-12 shrink-0 cursor-pointer rounded-full bg-surface transition-colors focus-visible:ring-2 focus-visible:ring-accent/40 focus-visible:ring-offset-2 focus-visible:outline-none disabled:cursor-default disabled:opacity-50 aria-checked:bg-accent">
    <span class="absolute top-0.5 left-0.5 size-6 rounded-full bg-white shadow transition-transform"
      :class="checked ? 'translate-x-5' : ''" />
  </button>
</template>
