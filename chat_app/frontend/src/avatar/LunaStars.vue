<script setup>
const STARS = [
  {
    path: "M0 -52C4.6 -18.2 9.2 -10.4 46 0C9.2 10.4 4.6 18.2 0 52C-4.6 18.2 -9.2 10.4 -46 0C-9.2 -10.4 -4.6 -18.2 0 -52Z",
    home: [993, 237],
    besideHeadset: [1064, 150],
  },
  {
    path: "M0 -34C2.9 -11.9 5.8 -6.8 29 0C5.8 6.8 2.9 11.9 0 34C-2.9 11.9 -5.8 6.8 -29 0C-5.8 -6.8 -2.9 -11.9 0 -34Z",
    home: [1089, 361],
    besideHeadset: [1178, 262],
  },
  {
    path: "M0 -44C3.6 -15.4 7.2 -8.8 36 0C7.2 8.8 3.6 15.4 0 44C-3.6 15.4 -7.2 8.8 -36 0C-7.2 -8.8 -3.6 -15.4 0 -44Z",
    home: [170, 847],
    besideHeadset: [104, 914],
  },
  {
    path: "M0 -28C2.3 -9.8 4.6 -5.6 23 0C4.6 5.6 2.3 9.8 0 28C-2.3 9.8 -4.6 5.6 -23 0C-4.6 -5.6 -2.3 -9.8 0 -28Z",
    home: [255, 947],
    besideHeadset: [214, 982],
  },
];

defineProps({
  besideHeadset: { type: Boolean, default: false },
});

const position = ([x, y]) => ({ transform: `translate(${x}px, ${y}px)` });
</script>

<template>
  <svg viewBox="56 62 1126 1030" class="overflow-visible">
    <defs>
      <linearGradient id="luna-star" x1="0" y1="0" x2="1" y2="1">
        <stop stop-color="#ffedcb" />
        <stop offset=".55" stop-color="#fddfae" />
        <stop offset="1" stop-color="#f6c68f" />
      </linearGradient>
    </defs>
    <g v-for="(star, i) in STARS" :key="i" class="place" :style="position(besideHeadset ? star.besideHeadset : star.home)">
      <path :d="star.path" class="star" :style="{ animationDelay: `${i * -990}ms` }" />
    </g>
  </svg>
</template>

<style scoped>
.place {
  transition: transform 450ms cubic-bezier(0.3, 1.2, 0.5, 1);
}

.star {
  fill: url(#luna-star);
  stroke: url(#luna-star);
  stroke-width: 9;
  stroke-linejoin: round;
  animation: twinkle 1.63s ease-in-out infinite alternate;
}

@keyframes twinkle {
  from {
    transform: scale(0.76);
  }
  to {
    transform: scale(1.04);
  }
}

@media (prefers-reduced-motion: reduce) {
  .place {
    transition: none;
  }

  .star {
    animation: none;
  }
}
</style>
