<script setup>
defineProps({ dark: { type: Boolean, default: false } });
</script>

<template>
  <div class="overflow-hidden rounded-xl border"
    :class="dark ? 'border-[#211f2a] bg-[#16151c] text-[#ecebf3]' : 'border-line bg-panel'">
    <div class="flex h-10 items-center gap-3 px-3"
      :class="dark ? 'bg-[#211f2a] font-mono text-xs text-[#a9a7ba]' : 'border-b border-line bg-surface text-sm text-muted'">
      <span class="flex shrink-0 gap-1.5" aria-hidden="true">
        <span v-for="dot in 3" :key="dot" class="size-2 rounded-full bg-current opacity-30" />
      </span>
      <slot name="bar" />
    </div>
    <div class="relative aspect-video">
      <slot />
    </div>
  </div>
</template>
