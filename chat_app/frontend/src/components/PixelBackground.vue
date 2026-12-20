<script setup>
import { onBeforeUnmount, onMounted, useTemplateRef } from "vue";

import { initBackground } from "../lib/pixelPattern.js";

const canvas = useTemplateRef("canvas");
let stop;

onMounted(() => {
  stop = initBackground(canvas.value);
});

onBeforeUnmount(() => stop?.());
</script>

<template>
  <canvas ref="canvas" aria-hidden="true" />
</template>
