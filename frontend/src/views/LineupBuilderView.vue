<template>
  <div class="pitch-page">
    <div class="pitch-topbar">
      <div>
        <h2>2D Tactical Lineup Pitch</h2>
        <p class="subtitle">
          Click any <strong>jersey</strong> or <strong>position text</strong> (like ST, LW, GK) to open the player name box.
        </p>
      </div>
      <div class="pitch-controls">
        <label class="inline-control">
          <span>Formation</span>
          <input
            v-model.trim="localFormation"
            placeholder="4-3-3"
            @change="syncFormation"
          />
        </label>
        <label class="inline-control">
          <span>Club Kit</span>
          <select v-model="kitTheme">
            <option value="barca">FC Barcelona (Blaugrana)</option>
            <option value="madrid">Real Madrid (Los Blancos)</option>
          </select>
        </label>
      </div>
    </div>

    <div class="stadium-2d-board" @click="closeEditor">
      <!-- Top-Right Formation Header matching reference layout -->
      <div class="formation-corner">
        <div class="formation-corner-code">{{ pitchData.code }}</div>
        <div class="formation-corner-sub">{{ pitchData.subtitle }}</div>
      </div>

      <!-- Flat 2D Green Football Pitch -->
      <div class="pitch-2d-field">
        <div class="halfway-line"></div>
        <div class="center-circle"></div>
        <div class="box-top"></div>
        <div class="box-top-six"></div>
        <div class="arc-top"></div>
        <div class="box-bottom"></div>
        <div class="box-bottom-six"></div>
        <div class="penalty-spot-bottom"></div>
        <div class="arc-bottom"></div>

        <!-- Aligned Formation Rows -->
        <div class="pitch-2d-rows">
          <div
            v-for="(row, rIdx) in pitchData.lines"
            :key="rIdx"
            class="pitch-2d-row"
          >
            <div
              v-for="slot in row"
              :key="slot.key"
              class="slot-2d-item"
              :class="{ 'slot-lift': slot.lift }"
            >
              <!-- Clickable Jersey -->
              <button
                type="button"
                class="jersey-btn"
                :title="`Click to set ${slot.pos} player`"
                @click.stop="openEditor(slot.key)"
              >
                <svg viewBox="0 0 64 58" class="jersey-svg" aria-hidden="true">
                  <!-- Goalkeeper Grey/White Kit -->
                  <template v-if="slot.pos === 'GK'">
                    <path
                      d="M18 6 L26 2 L38 2 L46 6 L60 16 L53 26 L46 21 L46 54 L18 54 L18 21 L11 26 L4 16 Z"
                      fill="#e5e7eb"
                      stroke="#374151"
                      stroke-width="2"
                    />
                    <path d="M18 21 L11 26 L4 16 L18 6 Z" fill="#cbd5e1" />
                    <path d="M46 21 L53 26 L60 16 L46 6 Z" fill="#cbd5e1" />
                    <path d="M25 3 Q32 10 39 3" fill="none" stroke="#1f2937" stroke-width="2.2" />
                  </template>
                  <!-- FC Barcelona Blaugrana Kit -->
                  <template v-else-if="kitTheme === 'barca'">
                    <path
                      d="M18 6 L26 2 L38 2 L46 6 L60 16 L53 26 L46 21 L46 54 L18 54 L18 21 L11 26 L4 16 Z"
                      fill="#004d98"
                      stroke="#091326"
                      stroke-width="2"
                    />
                    <rect x="23" y="4" width="6" height="49" fill="#a50044" />
                    <rect x="35" y="4" width="6" height="49" fill="#a50044" />
                    <path d="M25 3 Q32 10 39 3" fill="none" stroke="#febe10" stroke-width="2.2" />
                  </template>
                  <!-- Real Madrid White & Gold Kit -->
                  <template v-else>
                    <path
                      d="M18 6 L26 2 L38 2 L46 6 L60 16 L53 26 L46 21 L46 54 L18 54 L18 21 L11 26 L4 16 Z"
                      fill="#ffffff"
                      stroke="#1e293b"
                      stroke-width="2"
                    />
                    <path d="M18 6 L26 2 M46 6 L38 2" stroke="#febe10" stroke-width="2.5" />
                    <path d="M25 3 Q32 10 39 3" fill="none" stroke="#00529f" stroke-width="2.2" />
                  </template>
                </svg>
              </button>

              <!-- Inline Text Box when this Shirt or Position Text is Clicked -->
              <div v-if="activeSlotKey === slot.key" class="inline-name-box" @click.stop>
                <span class="box-pos-tag">{{ slot.pos }}</span>
                <input
                  ref="slotInputRef"
                  v-model.trim="editingName"
                  type="text"
                  :placeholder="`Enter ${slot.pos} name`"
                  @keyup.enter="saveSlotName(slot.key)"
                  @keyup.esc="closeEditor"
                />
                <button type="button" class="box-ok-btn" @click="saveSlotName(slot.key)">OK</button>
              </div>

              <!-- Clickable Position Text (ST, LW, GK...) & Entered Player Name -->
              <button
                v-else
                type="button"
                class="pos-text-trigger"
                @click.stop="openEditor(slot.key)"
              >
                <span class="pos-white-text">{{ slot.pos }}</span>
                <span v-if="tacticDraft.playersBySlot[slot.key]" class="assigned-player-pill">
                  {{ tacticDraft.playersBySlot[slot.key] }}
                </span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="pitch-footer-bar">
      <div class="pitch-footer-left">
        <button type="button" class="secondary" @click="autoFillPreset">
          Auto-Fill {{ kitTheme === 'barca' ? 'Barça' : 'Madrid' }} XI
        </button>
        <button type="button" class="secondary" @click="clearAllPlayers">
          Clear All
        </button>
      </div>
      <div class="pitch-footer-right">
        <button type="button" class="secondary" @click="router.push('/tactics')">
          Back
        </button>
        <button type="button" class="primary apply-btn" @click="applyLineupToPlan">
          Save Lineup to Match Plan ({{ assignedCount }}/11)
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick } from 'vue';
import { useRouter } from 'vue-router';
import { tacticDraft, buildPitchData } from '../stores/tacticDraft';

const router = useRouter();
const localFormation = ref(tacticDraft.formation || '4-3-3');
const kitTheme = ref(
  (tacticDraft.opponent || '').toLowerCase().includes('barca') ? 'madrid' : 'barca'
);

const activeSlotKey = ref(null);
const editingName = ref('');
const slotInputRef = ref(null);

const pitchData = computed(() => buildPitchData(localFormation.value));

const assignedCount = computed(() => {
  const flatKeys = new Set(pitchData.value.lines.flat().map((s) => s.key));
  return Object.entries(tacticDraft.playersBySlot).filter(
    ([k, v]) => flatKeys.has(k) && v && v.trim()
  ).length;
});

function syncFormation() {
  tacticDraft.formation = localFormation.value || '4-3-3';
}

async function openEditor(slotKey) {
  activeSlotKey.value = slotKey;
  editingName.value = tacticDraft.playersBySlot[slotKey] || '';
  await nextTick();
  const el = Array.isArray(slotInputRef.value) ? slotInputRef.value[0] : slotInputRef.value;
  if (el) {
    el.focus();
    el.select();
  }
}

function closeEditor() {
  if (activeSlotKey.value && editingName.value) {
    tacticDraft.playersBySlot[activeSlotKey.value] = editingName.value;
  }
  activeSlotKey.value = null;
  editingName.value = '';
}

function saveSlotName(slotKey) {
  if (editingName.value) {
    tacticDraft.playersBySlot[slotKey] = editingName.value;
  } else {
    delete tacticDraft.playersBySlot[slotKey];
  }
  activeSlotKey.value = null;
  editingName.value = '';
}

function clearAllPlayers() {
  tacticDraft.playersBySlot = {};
  activeSlotKey.value = null;
  editingName.value = '';
}

function autoFillPreset() {
  const barcaNames = ['Raphinha', 'Lewandowski', 'Yamal', 'Pedri', 'De Jong', 'Olmo', 'Balde', 'Cubarsi', 'Araujo', 'Kounde', 'Ter Stegen'];
  const madridNames = ['Vinicius Jr', 'Mbappe', 'Rodrygo', 'Bellingham', 'Tchouameni', 'Valverde', 'Mendy', 'Rudiger', 'Militao', 'Carvajal', 'Courtois'];
  const pool = kitTheme.value === 'barca' ? barcaNames : madridNames;

  const flatSlots = pitchData.value.lines.flat();
  const updated = {};
  flatSlots.forEach((slot, idx) => {
    updated[slot.key] = pool[idx % pool.length];
  });
  tacticDraft.playersBySlot = updated;
  activeSlotKey.value = null;
}

function applyLineupToPlan() {
  if (activeSlotKey.value) {
    saveSlotName(activeSlotKey.value);
  }
  tacticDraft.formation = localFormation.value || '4-3-3';
  const ordered = pitchData.value.lines
    .flat()
    .map((slot) => {
      const name = (tacticDraft.playersBySlot[slot.key] || '').trim();
      return name ? `${slot.pos}: ${name}` : null;
    })
    .filter(Boolean);

  if (ordered.length > 0) {
    tacticDraft.secret_lineup = ordered.join(' | ');
  }
  router.push('/tactics');
}
</script>
