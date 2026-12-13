<template>
  <svg
    v-if="isBarca"
    :width="size"
    :height="size"
    viewBox="0 0 64 64"
    class="club-logo-svg"
    :aria-label="club"
    role="img"
  >
    <defs>
      <clipPath :id="`fcb-clip-${uid}`">
        <path d="M10 10 L54 10 L54 34 C54 48 32 58 32 58 C32 58 10 48 10 34 Z" />
      </clipPath>
    </defs>
    <!-- Gold outer shield -->
    <path
      d="M8 8 L56 8 L56 34 C56 50 32 61 32 61 C32 61 8 50 8 34 Z"
      fill="#febe10"
      stroke="#091326"
      stroke-width="2"
    />
    <g :clip-path="`url(#fcb-clip-${uid})`">
      <!-- Top-left: St George Cross -->
      <rect x="10" y="10" width="22" height="17" fill="#ffffff" />
      <rect x="19" y="10" width="4" height="17" fill="#d90429" />
      <rect x="10" y="16.5" width="22" height="4" fill="#d90429" />
      <!-- Top-right: Catalan Senyera -->
      <rect x="32" y="10" width="22" height="17" fill="#febe10" />
      <rect x="35" y="10" width="3" height="17" fill="#d90429" />
      <rect x="41" y="10" width="3" height="17" fill="#d90429" />
      <rect x="47" y="10" width="3" height="17" fill="#d90429" />
      <!-- Bottom: Blaugrana stripes -->
      <rect x="10" y="33" width="44" height="26" fill="#004d98" />
      <rect x="14" y="33" width="6" height="26" fill="#a50044" />
      <rect x="26" y="33" width="6" height="26" fill="#a50044" />
      <rect x="38" y="33" width="6" height="26" fill="#a50044" />
      <rect x="50" y="33" width="5" height="26" fill="#a50044" />
      <!-- Middle gold sash -->
      <rect x="10" y="26.5" width="44" height="7.5" fill="#febe10" stroke="#091326" stroke-width="1" />
      <text
        x="32"
        y="32.4"
        text-anchor="middle"
        font-size="6.8"
        font-weight="900"
        fill="#091326"
        letter-spacing="0.8"
      >
        FCB
      </text>
      <!-- Center football -->
      <circle cx="32" cy="45.5" r="5.5" fill="#fff7ed" stroke="#091326" stroke-width="1.2" />
      <polygon points="32,42.5 34.4,44.2 33.5,47 30.5,47 29.6,44.2" fill="#091326" />
    </g>
    <!-- Inner shield stroke -->
    <path
      d="M10 10 L54 10 L54 34 C54 48 32 58 32 58 C32 58 10 48 10 34 Z"
      fill="none"
      stroke="#091326"
      stroke-width="1.4"
    />
  </svg>

  <svg
    v-else
    :width="size"
    :height="size"
    viewBox="0 0 64 64"
    class="club-logo-svg"
    :aria-label="club"
    role="img"
  >
    <defs>
      <clipPath :id="`rma-clip-${uid}`">
        <circle cx="32" cy="39" r="18.5" />
      </clipPath>
    </defs>
    <!-- Royal Crown -->
    <path
      d="M20 19 L18 11 L25 14 L32 8 L39 14 L46 11 L44 19 Z"
      fill="#febe10"
      stroke="#091326"
      stroke-width="1.5"
      stroke-linejoin="round"
    />
    <rect x="20" y="18.5" width="24" height="3.2" rx="1" fill="#d90429" stroke="#091326" stroke-width="1" />
    <circle cx="32" cy="6.5" r="2" fill="#febe10" stroke="#091326" stroke-width="0.9" />
    <circle cx="24" cy="15.5" r="1.1" fill="#00529f" />
    <circle cx="32" cy="14" r="1.2" fill="#d90429" />
    <circle cx="40" cy="15.5" r="1.1" fill="#00529f" />

    <!-- Outer gold ring -->
    <circle cx="32" cy="39" r="21" fill="#febe10" stroke="#091326" stroke-width="1.8" />
    <g :clip-path="`url(#rma-clip-${uid})`">
      <!-- Royal white base -->
      <circle cx="32" cy="39" r="18.5" fill="#ffffff" />
      <!-- Diagonal royal blue sash -->
      <polygon points="10,27 20,17 54,51 44,61" fill="#00529f" />
      <!-- Subtle gold inner ring highlight -->
      <circle cx="32" cy="39" r="15.5" fill="none" stroke="#febe10" stroke-width="1.3" opacity="0.9" />
      <!-- Stylized RMA monogram -->
      <text
        x="32"
        y="42.5"
        text-anchor="middle"
        font-size="10.5"
        font-weight="900"
        fill="#febe10"
        stroke="#091326"
        stroke-width="0.8"
        paint-order="stroke"
        letter-spacing="0.4"
      >
        RMA
      </text>
    </g>
    <circle cx="32" cy="39" r="18.5" fill="none" stroke="#091326" stroke-width="1.3" />
  </svg>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  club: {
    type: String,
    default: 'FC Barcelona',
  },
  size: {
    type: [Number, String],
    default: 32,
  },
});

const uid = Math.random().toString(36).slice(2, 8);
const isBarca = computed(() => {
  const normalized = (props.club || '').toLowerCase();
  return normalized.includes('barca') || normalized.includes('barcelona') || normalized.includes('fcb');
});
</script>
